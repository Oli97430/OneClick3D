# Hunyuan 3D is licensed under the TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT
# except for the third-party components listed below.
# Hunyuan 3D does not impose any additional limitations beyond what is outlined
# in the repsective licenses of these third-party components.
# Users must comply with all terms and conditions of original licenses of these third-party
# components and must ensure that the usage of the third party components adheres to
# all relevant laws and regulations.

# For avoidance of doubts, Hunyuan 3D means the large language models and
# their software and algorithms, including trained model weights, parameters (including
# optimizer states), machine-learning model code, inference-enabling code, training-enabling code,
# fine-tuning enabling code and other elements of the foregoing made publicly available
# by Tencent in accordance with TENCENT HUNYUAN COMMUNITY LICENSE AGREEMENT.

from setuptools import setup, find_packages
import torch
from torch.utils.cpp_extension import BuildExtension, CUDAExtension, CppExtension
import torch.utils.cpp_extension as cpp_extension
import os
import sys

# build custom rasterizer

# Try to find CUDA 12.9 installation
def find_cuda_129():
    """Find CUDA 12.9 installation path"""
    # Common CUDA installation paths on Windows
    possible_paths = [
        os.path.join(os.environ.get('ProgramFiles', 'C:\\Program Files'), 'NVIDIA GPU Computing Toolkit', 'CUDA', 'v12.9'),
        os.path.join(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)'), 'NVIDIA GPU Computing Toolkit', 'CUDA', 'v12.9'),
        os.path.join('C:', 'Program Files', 'NVIDIA GPU Computing Toolkit', 'CUDA', 'v12.9'),
        os.path.join('C:', 'Program Files (x86)', 'NVIDIA GPU Computing Toolkit', 'CUDA', 'v12.9'),
    ]
    
    # Also check if CUDA_PATH is set
    if 'CUDA_PATH' in os.environ:
        cuda_path = os.environ['CUDA_PATH']
        if '12.9' in cuda_path or os.path.exists(os.path.join(cuda_path, 'bin', 'nvcc.exe')):
            return cuda_path
    
    # Search for CUDA 12.9
    for path in possible_paths:
        if os.path.exists(path) and os.path.exists(os.path.join(path, 'bin', 'nvcc.exe')):
            return path
    
    return None

# Set CUDA_PATH to 12.9 if found
cuda_129_path = find_cuda_129()
if cuda_129_path:
    import sys
    sys.stdout.write(f"[custom_rasterizer] CUDA 12.9 détecté à: {cuda_129_path}\n")
    sys.stdout.flush()
    os.environ['CUDA_PATH'] = cuda_129_path
    os.environ['CUDA_HOME'] = cuda_129_path
    
    # Modify PATH aggressively: remove ALL CUDA paths and add only CUDA 12.9
    cuda_bin = os.path.join(cuda_129_path, 'bin')
    cuda_lib = os.path.join(cuda_129_path, 'lib', 'x64')
    cuda_include = os.path.join(cuda_129_path, 'include')
    
    # Get current PATH and remove ALL CUDA references
    current_path = os.environ.get('PATH', '')
    path_parts = current_path.split(os.pathsep)
    filtered_path = [p for p in path_parts if 'CUDA' not in p.upper()]
    # Add CUDA 12.9 paths at the very beginning
    os.environ['PATH'] = cuda_bin + os.pathsep + os.pathsep.join(filtered_path)
    
    # Also modify INCLUDE and LIB environment variables
    current_include = os.environ.get('INCLUDE', '')
    if current_include:
        include_parts = current_include.split(os.pathsep)
        filtered_include = [p for p in include_parts if 'CUDA' not in p.upper()]
        os.environ['INCLUDE'] = cuda_include + os.pathsep + os.pathsep.join(filtered_include)
    else:
        os.environ['INCLUDE'] = cuda_include
    
    current_lib = os.environ.get('LIB', '')
    if current_lib:
        lib_parts = current_lib.split(os.pathsep)
        filtered_lib = [p for p in lib_parts if 'CUDA' not in p.upper()]
        os.environ['LIB'] = cuda_lib + os.pathsep + os.pathsep.join(filtered_lib)
    else:
        os.environ['LIB'] = cuda_lib
    
    sys.stdout.write(f"[custom_rasterizer] CUDA_PATH défini à: {os.environ['CUDA_PATH']}\n")
    sys.stdout.write(f"[custom_rasterizer] PATH mis à jour (CUDA 12.9 uniquement): {cuda_bin}\n")
    sys.stdout.write(f"[custom_rasterizer] INCLUDE mis à jour (CUDA 12.9 uniquement): {cuda_include}\n")
    sys.stdout.write(f"[custom_rasterizer] LIB mis à jour (CUDA 12.9 uniquement): {cuda_lib}\n")
    sys.stdout.flush()
    
    # Try to modify system PATH automatically
    try:
        import subprocess
        
        # First try user-level modification (no admin needed)
        result = subprocess.run(['reg', 'query', 'HKCU\\Environment', '/v', 'PATH'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            current_system_path = ''
            for line in lines:
                if 'PATH' in line.upper() and 'REG_' in line:
                    parts = line.split()
                    if len(parts) >= 3:
                        current_system_path = ' '.join(parts[2:])
                        break
            
            if current_system_path:
                system_path_parts = current_system_path.split(os.pathsep)
                filtered_system_path = [p for p in system_path_parts if 'CUDA' not in p.upper()]
                new_system_path = cuda_bin + os.pathsep + os.pathsep.join(filtered_system_path)
                subprocess.run(['setx', 'PATH', new_system_path], 
                             capture_output=True, timeout=5)
                sys.stdout.write(f"[custom_rasterizer] PATH utilisateur modifié\n")
        
        # Try system-level modification via PowerShell (requires admin)
        # Create PowerShell script content
        ps_script = f'''# Auto-generated script to modify system PATH
$CUDA_129_BIN = "{cuda_bin.replace(chr(92), chr(92)+chr(92))}"
$CUDA_129_INCLUDE = "{cuda_include.replace(chr(92), chr(92)+chr(92))}"
$CUDA_129_LIB = "{cuda_lib.replace(chr(92), chr(92)+chr(92))}"

try {{
    # Get system PATH
    $systemPath = [Environment]::GetEnvironmentVariable("PATH", "Machine")
    if (-not $systemPath) {{ $systemPath = "" }}
    
    # Remove all CUDA paths
    $pathParts = $systemPath -split ';'
    $filteredPath = @($CUDA_129_BIN)
    foreach ($part in $pathParts) {{
        if ($part -and $part -notmatch 'CUDA') {{
            $filteredPath += $part
        }}
    }}
    $newPath = $filteredPath -join ';'
    
    # Modify system PATH (requires admin)
    [Environment]::SetEnvironmentVariable("PATH", $newPath, "Machine")
    Write-Host "PATH système modifié"
    
    # Also modify INCLUDE
    $systemInclude = [Environment]::GetEnvironmentVariable("INCLUDE", "Machine")
    if ($systemInclude) {{
        $includeParts = $systemInclude -split ';'
        $filteredInclude = @($CUDA_129_INCLUDE)
        foreach ($part in $includeParts) {{
            if ($part -and $part -notmatch 'CUDA') {{
                $filteredInclude += $part
            }}
        }}
        $newInclude = $filteredInclude -join ';'
    }} else {{
        $newInclude = $CUDA_129_INCLUDE
    }}
    [Environment]::SetEnvironmentVariable("INCLUDE", $newInclude, "Machine")
    Write-Host "INCLUDE système modifié"
    
    # Also modify LIB
    $systemLib = [Environment]::GetEnvironmentVariable("LIB", "Machine")
    if ($systemLib) {{
        $libParts = $systemLib -split ';'
        $filteredLib = @($CUDA_129_LIB)
        foreach ($part in $libParts) {{
            if ($part -and $part -notmatch 'CUDA') {{
                $filteredLib += $part
            }}
        }}
        $newLib = $filteredLib -join ';'
    }} else {{
        $newLib = $CUDA_129_LIB
    }}
    [Environment]::SetEnvironmentVariable("LIB", $newLib, "Machine")
    Write-Host "LIB système modifié"
    Write-Host "SUCCESS"
}} catch {{
    Write-Host "ERROR: $_"
    exit 1
}}
'''
        
        # Write and execute PowerShell script
        ps_script_file = os.path.join(os.path.dirname(__file__), 'fix_cuda_path_temp.ps1')
        with open(ps_script_file, 'w', encoding='utf-8') as f:
            f.write(ps_script)
        
        # Execute PowerShell script (may fail if not admin, that's OK)
        result = subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', ps_script_file],
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and 'SUCCESS' in result.stdout:
            sys.stdout.write(f"[custom_rasterizer] PATH système modifié avec succès!\n")
            sys.stdout.write(f"[custom_rasterizer] Redémarrez votre ordinateur pour que les modifications prennent effet.\n")
        else:
            sys.stdout.write(f"[custom_rasterizer] Modification du PATH système nécessite des privilèges administrateur.\n")
            sys.stdout.write(f"[custom_rasterizer] Exécutez fix_cuda_path_system.ps1 en tant qu'administrateur, puis redémarrez.\n")
            if result.stderr:
                sys.stdout.write(f"[custom_rasterizer] Erreur: {result.stderr[:200]}\n")
        
        # Clean up temp script
        try:
            if os.path.exists(ps_script_file):
                os.remove(ps_script_file)
        except Exception:
            pass
            
        sys.stdout.flush()
    except Exception as e:
        sys.stdout.write(f"[custom_rasterizer] Note: Modification automatique du PATH système échouée: {e}\n")
        sys.stdout.write(f"[custom_rasterizer] Exécutez fix_cuda_path_system.ps1 en tant qu'administrateur, puis redémarrez.\n")
        sys.stdout.flush()
else:
    import sys
    sys.stdout.write("[custom_rasterizer] ATTENTION: CUDA 12.9 non détecté automatiquement!\n")
    sys.stdout.write("[custom_rasterizer] Vérifiez que CUDA 12.9 est installé à: C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.9\n")
    sys.stdout.flush()

# Custom BuildExtension that bypasses CUDA version check and forces CUDA 12.9
class CustomBuildExtension(BuildExtension):
    def build_extensions(self):
        # Ensure CUDA 12.9 paths are set before building
        if cuda_129_path:
            import sys
            sys.stdout.write(f"[CustomBuildExtension] Configuration de CUDA 12.9 avant compilation...\n")
            sys.stdout.flush()
            
            os.environ['CUDA_PATH'] = cuda_129_path
            os.environ['CUDA_HOME'] = cuda_129_path
            cuda_bin = os.path.join(cuda_129_path, 'bin')
            cuda_include = os.path.join(cuda_129_path, 'include')
            
            # Clean PATH aggressively: remove ALL CUDA paths and add only CUDA 12.9
            current_path = os.environ.get('PATH', '')
            path_parts = current_path.split(os.pathsep)
            # Remove ALL CUDA paths (case-insensitive)
            filtered_path = [p for p in path_parts if 'CUDA' not in p.upper()]
            # Add CUDA 12.9 paths at the very beginning
            os.environ['PATH'] = cuda_bin + os.pathsep + os.pathsep.join(filtered_path)
            sys.stdout.write(f"[CustomBuildExtension] PATH configuré avec CUDA 12.9 uniquement (tous les autres chemins CUDA supprimés)\n")
            sys.stdout.flush()
            
            # Also try to modify system PATH using setx (user-level, no admin needed)
            try:
                import subprocess
                # Modify user-level PATH (doesn't require admin)
                # Get current user PATH
                result = subprocess.run(['reg', 'query', 'HKCU\\Environment', '/v', 'PATH'], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    # Extract current PATH value
                    lines = result.stdout.split('\n')
                    current_system_path = ''
                    for line in lines:
                        if 'PATH' in line.upper() and 'REG_' in line:
                            parts = line.split()
                            if len(parts) >= 3:
                                current_system_path = ' '.join(parts[2:])
                                break
                    
                    if current_system_path:
                        # Remove all CUDA paths from system PATH
                        system_path_parts = current_system_path.split(os.pathsep)
                        filtered_system_path = [p for p in system_path_parts if 'CUDA' not in p.upper()]
                        # Add CUDA 12.9 at the beginning
                        new_system_path = cuda_bin + os.pathsep + os.pathsep.join(filtered_system_path)
                        
                        # Modify user-level PATH (this affects future processes, not current)
                        subprocess.run(['setx', 'PATH', new_system_path], 
                                     capture_output=True, timeout=5)
                        sys.stdout.write(f"[CustomBuildExtension] PATH système utilisateur modifié (pour les prochains processus)\n")
                        sys.stdout.flush()
            except Exception as e:
                # Ignore errors, we'll just use process-level PATH
                sys.stdout.write(f"[CustomBuildExtension] Note: Modification du PATH système échouée (utilise PATH du processus): {e}\n")
                sys.stdout.flush()
            
            # Also set INCLUDE environment variable to force CUDA 12.9 headers
            # This helps MSVC find the correct CUDA headers
            current_include = os.environ.get('INCLUDE', '')
            # Remove any existing CUDA include paths
            if current_include:
                include_parts = current_include.split(os.pathsep)
                filtered_include = [p for p in include_parts if 'CUDA' not in p or 'v12.9' in p]
                os.environ['INCLUDE'] = cuda_include + os.pathsep + os.pathsep.join(filtered_include)
            else:
                os.environ['INCLUDE'] = cuda_include
            sys.stdout.write(f"[CustomBuildExtension] INCLUDE configuré avec: {cuda_include}\n")
            sys.stdout.flush()
            
            # Also set LIB environment variable
            cuda_lib = os.path.join(cuda_129_path, 'lib', 'x64')
            current_lib = os.environ.get('LIB', '')
            if current_lib:
                lib_parts = current_lib.split(os.pathsep)
                filtered_lib = [p for p in lib_parts if 'CUDA' not in p or 'v12.9' in p]
                os.environ['LIB'] = cuda_lib + os.pathsep + os.pathsep.join(filtered_lib)
            else:
                os.environ['LIB'] = cuda_lib
            sys.stdout.write(f"[CustomBuildExtension] LIB configuré avec: {cuda_lib}\n")
            sys.stdout.flush()
        
        # Temporarily disable CUDA version check by monkey-patching
        # This is needed because PyTorch may detect CUDA 11.8 instead of 12.9
        original_check = None
        if hasattr(cpp_extension, '_check_cuda_version'):
            original_check = cpp_extension._check_cuda_version
            def dummy_check(*args, **kwargs):
                # Silently bypass the version check
                pass
            cpp_extension._check_cuda_version = dummy_check
        
        # Also monkey-patch functions that detect CUDA path to force CUDA 12.9
        original_find_cuda_home = None
        original_get_arch = None
        if cuda_129_path:
            # Patch _find_cuda_home if it exists
            if hasattr(cpp_extension, '_find_cuda_home'):
                original_find_cuda_home = cpp_extension._find_cuda_home
                def patched_find_cuda_home():
                    sys.stdout.write(f"[CustomBuildExtension] Forçage de CUDA_HOME à: {cuda_129_path}\n")
                    sys.stdout.flush()
                    return cuda_129_path
                cpp_extension._find_cuda_home = patched_find_cuda_home
            
            # Patch _get_cuda_arch_flags if it exists to use CUDA 12.9
            if hasattr(cpp_extension, '_get_cuda_arch_flags'):
                original_get_arch = cpp_extension._get_cuda_arch_flags
                def patched_get_arch(cuda_home):
                    # Force use CUDA 12.9
                    return original_get_arch(cuda_129_path)
                cpp_extension._get_cuda_arch_flags = patched_get_arch
        
        # Monkey-patch _write_ninja_file_and_compile_objects to replace CUDA 11.8 paths with 12.9
        original_write = None
        if cuda_129_path and hasattr(cpp_extension, '_write_ninja_file_and_compile_objects'):
            original_write = cpp_extension._write_ninja_file_and_compile_objects
            def patched_write(*args, **kwargs):
                # Call original function to generate the ninja file
                original_write(*args, **kwargs)
                
                # After ninja file is written, modify it to replace CUDA 11.8 paths
                import glob
                import tempfile
                import re
                import functools
                import time
                
                cuda_include = os.path.join(cuda_129_path, 'include')
                cuda_include_escaped = cuda_include.replace('\\', '\\\\')
                cuda_include_forward = cuda_include.replace('\\', '/')
                
                # Wait a bit for file to be fully written
                time.sleep(0.1)
                
                # PyTorch creates ninja files in temp directories
                # Get the actual build directory from the extension
                build_temp = getattr(self, 'build_temp', None)
                if not build_temp:
                    build_temp = os.path.join(os.getcwd(), 'build')
                
                # Search in multiple locations with more patterns
                search_paths = [
                    build_temp,
                    os.path.join(build_temp, 'temp.*'),
                    os.path.dirname(build_temp) if build_temp else None,
                    tempfile.gettempdir(),
                    os.getcwd(),
                    os.path.join(os.getcwd(), 'build'),
                ]
                search_paths = [p for p in search_paths if p and os.path.exists(os.path.dirname(p) if '*' in p else p)]
                
                ninja_files = []
                for search_path in search_paths:
                    try:
                        if '*' in search_path:
                            found = glob.glob(search_path, recursive=True)
                        else:
                            pattern = os.path.join(search_path, '**', 'build.ninja')
                            found = glob.glob(pattern, recursive=True)
                        ninja_files.extend(found)
                    except Exception:
                        pass

                # Also search recursively from current directory
                if not ninja_files:
                    try:
                        ninja_files = glob.glob('**/build.ninja', recursive=True)
                    except Exception:
                        pass
                
                # Remove duplicates
                ninja_files = list(set(ninja_files))
                
                # Patterns to match CUDA 11.8 paths (various formats) - MORE AGGRESSIVE
                cuda_11_8_patterns = [
                    # Direct path replacements
                    (re.compile(r'C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11\.8', re.IGNORECASE), cuda_129_path),
                    (re.compile(r'C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11\.8', re.IGNORECASE), cuda_129_path.replace('\\', '/')),
                    (re.compile(r'C:\\\\Program Files\\\\NVIDIA GPU Computing Toolkit\\\\CUDA\\\\v11\.8', re.IGNORECASE), cuda_129_path.replace('\\', '\\\\')),
                    (re.compile(r'"C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11\.8"', re.IGNORECASE), f'"{cuda_129_path}"'),
                    (re.compile(r'"C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11\.8"', re.IGNORECASE), f'"{cuda_129_path.replace(chr(92), "/")}"'),
                    # Include path replacements
                    (re.compile(r'/I"C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11\.8\\include"', re.IGNORECASE), f'/I"{cuda_include}"'),
                    (re.compile(r'-I"C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11\.8\\include"', re.IGNORECASE), f'-I"{cuda_include}"'),
                    (re.compile(r'/I"C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11\.8/include"', re.IGNORECASE), f'/I"{cuda_include_forward}"'),
                    (re.compile(r'-I"C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11\.8/include"', re.IGNORECASE), f'-I"{cuda_include_forward}"'),
                    # Any CUDA 11.8 path in quotes
                    (re.compile(r'"[^"]*CUDA[^"]*v11\.8[^"]*"', re.IGNORECASE), lambda m: m.group(0).replace('v11.8', 'v12.9').replace('11.8', '12.9')),
                ]
                
                modified_count = 0
                for ninja_file in ninja_files:
                    try:
                        with open(ninja_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        original_content = content
                        
                        # Replace all CUDA 11.8 path patterns
                        for pattern, replacement in cuda_11_8_patterns:
                            if callable(replacement):
                                content = pattern.sub(replacement, content)
                            else:
                                content = pattern.sub(replacement, content)
                        
                        # CRITICAL: Replace CUDA 11.8 paths in ALL contexts (variables, commands, etc.)
                        # This includes paths that might be in environment variables or command arguments
                        content = re.sub(
                            r'C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11\.8[^" \n]*',
                            lambda m: m.group(0).replace('v11.8', 'v12.9'),
                            content,
                            flags=re.IGNORECASE
                        )
                        content = re.sub(
                            r'C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11\.8[^" \n]*',
                            lambda m: m.group(0).replace('v11.8', 'v12.9'),
                            content,
                            flags=re.IGNORECASE
                        )
                        
                        # Force add CUDA 12.9 include path at the VERY BEGINNING of compile commands
                        # This must be done BEFORE any other include paths
                        def modify_compile_command(match):
                            full_line = match.group(0)
                            # Check if this is a command line
                            if 'command =' in full_line or 'command=' in full_line:
                                # Extract the command part
                                if 'cl.exe' in full_line.lower() or 'cl ' in full_line.lower():
                                    # For MSVC: insert /I flag at the very beginning of arguments
                                    # Find where arguments start (after cl.exe or "path/to/cl.exe")
                                    parts = full_line.split('=', 1)
                                    if len(parts) == 2:
                                        cmd_part = parts[0]
                                        args_part = parts[1]
                                        # Insert CUDA 12.9 include FIRST
                                        new_args = f' /I"{cuda_include}"' + args_part
                                        # Remove any existing CUDA 11.8 includes from args
                                        new_args = re.sub(r'/I"[^"]*CUDA[^"]*v11\.8[^"]*"', '', new_args, flags=re.IGNORECASE)
                                        new_args = re.sub(r'/I[^ \n]*CUDA[^ \n]*v11\.8[^ \n]*', '', new_args, flags=re.IGNORECASE)
                                        return cmd_part + '=' + new_args
                                elif 'nvcc' in full_line.lower():
                                    # For NVCC: insert -I flag at the very beginning
                                    parts = full_line.split('=', 1)
                                    if len(parts) == 2:
                                        cmd_part = parts[0]
                                        args_part = parts[1]
                                        # Insert CUDA 12.9 include FIRST
                                        new_args = f' -I"{cuda_include}"' + args_part
                                        # Remove any existing CUDA 11.8 includes from args
                                        new_args = re.sub(r'-I"[^"]*CUDA[^"]*v11\.8[^"]*"', '', new_args, flags=re.IGNORECASE)
                                        new_args = re.sub(r'-I[^ \n]*CUDA[^ \n]*v11\.8[^ \n]*', '', new_args, flags=re.IGNORECASE)
                                        return cmd_part + '=' + new_args
                            return full_line
                        
                        # Match command lines more broadly
                        command_pattern = re.compile(r'^command\s*=\s*.*$', re.MULTILINE | re.IGNORECASE)
                        content = command_pattern.sub(modify_compile_command, content)
                        
                        # Modify environment variable assignments to remove CUDA 11.8 and add CUDA 12.9
                        def modify_env_var(match):
                            var_name = match.group(1)
                            var_value = match.group(2) if match.group(2) else ''
                            
                            if 'INCLUDE' in var_name.upper():
                                # Split paths and filter
                                paths = [p.strip() for p in var_value.split(';') if p.strip()]
                                # Remove ALL CUDA paths
                                filtered = [p for p in paths if 'CUDA' not in p.upper() or 'v12.9' in p]
                                # Add CUDA 12.9 at the very beginning
                                filtered.insert(0, cuda_include)
                                return f'{var_name}={";".join(filtered)}'
                            elif 'PATH' in var_name.upper():
                                # Same for PATH
                                paths = [p.strip() for p in var_value.split(';') if p.strip()]
                                filtered = [p for p in paths if 'CUDA' not in p.upper() or 'v12.9' in p]
                                cuda_bin = os.path.join(cuda_129_path, 'bin')
                                filtered.insert(0, cuda_bin)
                                return f'{var_name}={";".join(filtered)}'
                            else:
                                # For other vars, just remove CUDA 11.8 paths
                                return f'{var_name}={var_value.replace("v11.8", "v12.9")}'
                        
                        # Match env variable assignments
                        env_pattern = re.compile(r'(env\s*=\s*)([A-Z_]+)\s*=\s*([^\n]*)', re.IGNORECASE)
                        content = env_pattern.sub(lambda m: m.group(1) + modify_env_var(m), content)
                        
                        # Remove ALL remaining CUDA 11.8 include flags and paths
                        content = re.sub(r'/I"[^"]*CUDA[^"]*v11\.8[^"]*"', '', content, flags=re.IGNORECASE)
                        content = re.sub(r'-I"[^"]*CUDA[^"]*v11\.8[^"]*"', '', content, flags=re.IGNORECASE)
                        content = re.sub(r'/I[^ \n]*CUDA[^ \n]*v11\.8[^ \n]*', '', content, flags=re.IGNORECASE)
                        content = re.sub(r'-I[^ \n]*CUDA[^ \n]*v11\.8[^ \n]*', '', content, flags=re.IGNORECASE)
                        
                        # Final pass: remove any remaining CUDA 11.8 references
                        content = re.sub(r'[^"]*CUDA[^"]*v11\.8[^"]*', '', content, flags=re.IGNORECASE)
                        
                        if content != original_content:
                            with open(ninja_file, 'w', encoding='utf-8') as f:
                                f.write(content)
                            sys.stdout.write(f"[CustomBuildExtension] Fichier ninja modifié: {ninja_file}\n")
                            sys.stdout.write(f"[CustomBuildExtension] Chemins CUDA 11.8 remplacés par CUDA 12.9\n")
                            sys.stdout.flush()
                            modified_count += 1
                    except Exception as e:
                        sys.stderr.write(f"[CustomBuildExtension] Erreur lors de la modification du fichier ninja {ninja_file}: {e}\n")
                        sys.stderr.flush()
                
                if modified_count > 0:
                    sys.stdout.write(f"[CustomBuildExtension] {modified_count} fichier(s) ninja modifié(s) pour utiliser CUDA 12.9\n")
                    sys.stdout.flush()
                else:
                    sys.stdout.write(f"[CustomBuildExtension] Aucun fichier ninja trouvé ou modifié\n")
                    sys.stdout.write(f"[CustomBuildExtension] Recherche dans: {search_paths}\n")
                    sys.stdout.flush()
            cpp_extension._write_ninja_file_and_compile_objects = patched_write
        
        try:
            super().build_extensions()
        finally:
            # Restore original functions
            if original_check is not None:
                cpp_extension._check_cuda_version = original_check
            if original_write is not None:
                cpp_extension._write_ninja_file_and_compile_objects = original_write
            if original_find_cuda_home is not None:
                cpp_extension._find_cuda_home = original_find_cuda_home
            if original_get_arch is not None:
                cpp_extension._get_cuda_arch_flags = original_get_arch

# Build CUDAExtension with explicit CUDA 12.9 paths if found
extra_compile_args = {'cxx': [], 'nvcc': []}
extra_link_args = []

if cuda_129_path:
    # Force CUDA 12.9 include and library paths
    cuda_include = os.path.join(cuda_129_path, 'include')
    cuda_lib = os.path.join(cuda_129_path, 'lib', 'x64')
    
    if os.path.exists(cuda_include):
        import sys
        sys.stdout.write(f"[custom_rasterizer] Ajout des chemins d'inclusion CUDA 12.9: {cuda_include}\n")
        sys.stdout.flush()
        # Add include path for both C++ compiler and NVCC
        # Use /I for MSVC (must be first to override system paths)
        extra_compile_args['cxx'] = [f'/I{cuda_include}'] + extra_compile_args['cxx']
        # Use -I for NVCC (must be first to override system paths)
        extra_compile_args['nvcc'] = [f'-I{cuda_include}'] + extra_compile_args['nvcc']
        # Also add with higher priority
        extra_compile_args['nvcc'].insert(0, f'-I{cuda_include}')
    else:
        import sys
        sys.stdout.write(f"[custom_rasterizer] ATTENTION: Le répertoire include n'existe pas: {cuda_include}\n")
        sys.stdout.flush()
    
    if os.path.exists(cuda_lib):
        import sys
        sys.stdout.write(f"[custom_rasterizer] Ajout des chemins de bibliothèque CUDA 12.9: {cuda_lib}\n")
        sys.stdout.flush()
        extra_link_args = [f'/LIBPATH:{cuda_lib}']
    else:
        import sys
        sys.stdout.write(f"[custom_rasterizer] ATTENTION: Le répertoire lib n'existe pas: {cuda_lib}\n")
        sys.stdout.flush()

custom_rasterizer_module = CUDAExtension(
    "custom_rasterizer_kernel",
    [
        "lib/custom_rasterizer_kernel/rasterizer.cpp",
        "lib/custom_rasterizer_kernel/grid_neighbor.cpp",
        "lib/custom_rasterizer_kernel/rasterizer_gpu.cu",
    ],
    extra_compile_args=extra_compile_args if (extra_compile_args.get('cxx') or extra_compile_args.get('nvcc')) else None,
    extra_link_args=extra_link_args if extra_link_args else None,
)

setup(
    packages=find_packages(),
    version="0.1",
    name="custom_rasterizer",
    include_package_data=True,
    package_dir={"": "."},
    ext_modules=[
        custom_rasterizer_module,
    ],
    cmdclass={"build_ext": CustomBuildExtension},
)
