"""Generate OneClick3D logo - by Olivier Hoarau"""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_logo(size=512):
    """Create a modern 3D-themed logo"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # === Background circle with gradient effect ===
    for i in range(int(size * 0.48), 0, -1):
        ratio = i / (size * 0.48)
        r = int(20 + (45 - 20) * ratio)
        g = int(10 + (25 - 10) * ratio)
        b = int(60 + (120 - 60) * ratio)
        draw.ellipse(
            [cx - i, cy - i, cx + i, cy + i],
            fill=(r, g, b, 255)
        )

    # === Inner glow ring ===
    ring_r = int(size * 0.42)
    for i in range(6):
        r = ring_r - i
        alpha = int(80 - i * 12)
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=(100, 180, 255, alpha),
            width=2
        )

    # === 3D Cube (isometric) ===
    cube_size = size * 0.18
    cube_cx = cx
    cube_cy = cy - size * 0.05

    # Isometric angles
    angle_left = math.radians(210)
    angle_right = math.radians(330)
    angle_up = math.radians(90)

    dx_l = math.cos(angle_left) * cube_size
    dy_l = -math.sin(angle_left) * cube_size
    dx_r = math.cos(angle_right) * cube_size
    dy_r = -math.sin(angle_right) * cube_size
    dy_up = -cube_size * 0.95

    # Cube vertices
    # Top face
    top_center = (cube_cx, cube_cy + dy_up)
    top_left = (cube_cx + dx_l, cube_cy + dy_l + dy_up)
    top_right = (cube_cx + dx_r, cube_cy + dy_r + dy_up)
    top_back = (cube_cx + dx_l + dx_r, cube_cy + dy_l + dy_r + dy_up)

    # Bottom face
    bot_center = (cube_cx, cube_cy)
    bot_left = (cube_cx + dx_l, cube_cy + dy_l)
    bot_right = (cube_cx + dx_r, cube_cy + dy_r)
    bot_back = (cube_cx + dx_l + dx_r, cube_cy + dy_l + dy_r)

    # Draw faces (back to front)
    # Left face (darker)
    draw.polygon([bot_center, bot_left, top_left, top_center], fill=(60, 130, 220, 220))
    # Right face (medium)
    draw.polygon([bot_center, bot_right, top_right, top_center], fill=(80, 160, 255, 220))
    # Top face (lightest)
    draw.polygon([top_center, top_left, top_back, top_right], fill=(120, 200, 255, 230))

    # Cube edges (bright)
    edge_color = (180, 230, 255, 255)
    edge_width = max(2, size // 180)
    draw.line([top_center, top_left], fill=edge_color, width=edge_width)
    draw.line([top_center, top_right], fill=edge_color, width=edge_width)
    draw.line([top_left, top_back], fill=edge_color, width=edge_width)
    draw.line([top_right, top_back], fill=edge_color, width=edge_width)
    draw.line([top_center, bot_center], fill=edge_color, width=edge_width)
    draw.line([top_left, bot_left], fill=edge_color, width=edge_width)
    draw.line([top_right, bot_right], fill=edge_color, width=edge_width)
    draw.line([bot_center, bot_left], fill=edge_color, width=edge_width)
    draw.line([bot_center, bot_right], fill=edge_color, width=edge_width)

    # === Orbiting particles (3D generation effect) ===
    num_particles = 12
    orbit_r = size * 0.30
    for i in range(num_particles):
        angle = (2 * math.pi * i / num_particles) + math.radians(15)
        px = cx + math.cos(angle) * orbit_r
        py = cy + math.sin(angle) * orbit_r * 0.5 - size * 0.02
        p_size = max(3, int(size * 0.012 + math.sin(angle * 2) * size * 0.006))
        alpha = int(150 + 100 * math.sin(angle))
        color = (130, 200, 255, min(255, alpha))
        draw.ellipse([px - p_size, py - p_size, px + p_size, py + p_size], fill=color)

    # === "1" click symbol overlay on cube top ===
    try:
        font_size = int(size * 0.12)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", font_size)
        # Draw "1" centered on cube
        one_x = cube_cx - font_size * 0.25
        one_y = cube_cy - size * 0.14
        draw.text((one_x + 2, one_y + 2), "1", fill=(0, 0, 0, 100), font=font)
        draw.text((one_x, one_y), "1", fill=(255, 255, 255, 240), font=font)
    except Exception:
        pass

    # === Text "OneClick3D" ===
    try:
        title_size = int(size * 0.095)
        title_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", title_size)
        title = "OneClick3D"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        tw = bbox[2] - bbox[0]
        tx = cx - tw // 2
        ty = cy + size * 0.26
        # Shadow
        draw.text((tx + 2, ty + 2), title, fill=(0, 0, 0, 150), font=title_font)
        # Main text with gradient effect (left=cyan, right=blue)
        draw.text((tx, ty), title, fill=(100, 210, 255, 255), font=title_font)
    except Exception:
        pass

    # === Author credit ===
    try:
        author_size = int(size * 0.042)
        author_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", author_size)
        author = "by Olivier Hoarau"
        bbox = draw.textbbox((0, 0), author, font=author_font)
        aw = bbox[2] - bbox[0]
        ax = cx - aw // 2
        ay = ty + title_size + size * 0.02
        draw.text((ax, ay), author, fill=(160, 180, 200, 200), font=author_font)
    except Exception:
        pass

    return img


def create_favicon(logo, size=32):
    """Create a simplified favicon from the logo"""
    # Crop to the icon part (cube + circle, no text)
    w, h = logo.size
    crop_box = (int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.65))
    icon = logo.crop(crop_box)
    icon = icon.resize((size, size), Image.LANCZOS)
    return icon


def create_ico(logo, path):
    """Create .ico file with multiple sizes"""
    sizes = [16, 32, 48, 64, 128, 256]
    icons = []
    w, h = logo.size
    crop_box = (int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.65))
    icon_base = logo.crop(crop_box)
    for s in sizes:
        icons.append(icon_base.resize((s, s), Image.LANCZOS))
    icons[0].save(path, format='ICO', sizes=[(s, s) for s in sizes], append_images=icons[1:])


if __name__ == '__main__':
    import os

    base = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base, 'assets', 'branding')
    os.makedirs(assets_dir, exist_ok=True)

    print("Generating OneClick3D logo...")

    # Full logo (512x512)
    logo = create_logo(512)
    logo_path = os.path.join(assets_dir, 'logo.png')
    logo.save(logo_path, 'PNG')
    print(f"  Logo saved: {logo_path}")

    # Favicon (32x32 PNG)
    favicon = create_favicon(logo, 32)
    favicon_path = os.path.join(assets_dir, 'favicon.png')
    favicon.save(favicon_path, 'PNG')
    print(f"  Favicon saved: {favicon_path}")

    # Large favicon for Gradio (192x192)
    favicon_lg = create_favicon(logo, 192)
    favicon_lg_path = os.path.join(assets_dir, 'favicon_lg.png')
    favicon_lg.save(favicon_lg_path, 'PNG')
    print(f"  Favicon (large) saved: {favicon_lg_path}")

    # ICO for Windows launcher
    ico_path = os.path.join(assets_dir, 'oneclick3d.ico')
    create_ico(logo, ico_path)
    print(f"  ICO saved: {ico_path}")

    # Banner (wide version for UI header)
    banner = Image.new('RGBA', (800, 200), (0, 0, 0, 0))
    banner_draw = ImageDraw.Draw(banner)

    # Dark background bar
    for y in range(200):
        ratio = y / 200
        r = int(15 + 10 * ratio)
        g = int(8 + 8 * ratio)
        b = int(40 + 30 * ratio)
        banner_draw.line([(0, y), (799, y)], fill=(r, g, b, 240))

    # Paste scaled logo on left
    logo_small = logo.resize((180, 180), Image.LANCZOS)
    banner.paste(logo_small, (10, 10), logo_small)

    try:
        title_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 52)
        sub_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
        author_font = ImageFont.truetype("C:/Windows/Fonts/ariali.ttf", 16)

        banner_draw.text((200, 40), "OneClick3D", fill=(100, 210, 255, 255), font=title_font)
        banner_draw.text((200, 105), "AI-Powered 3D Generation", fill=(160, 190, 220, 220), font=sub_font)
        banner_draw.text((200, 140), "by Olivier Hoarau", fill=(140, 160, 180, 180), font=author_font)
    except Exception:
        pass

    # Decorative line
    banner_draw.line([(200, 132), (550, 132)], fill=(80, 160, 255, 100), width=1)

    banner_path = os.path.join(assets_dir, 'banner.png')
    banner.save(banner_path, 'PNG')
    print(f"  Banner saved: {banner_path}")

    print("\nAll branding assets generated successfully!")
