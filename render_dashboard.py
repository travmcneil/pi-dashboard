import json
import textwrap
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

# --- Config ---
WIDTH, HEIGHT = 1920, 1080  # adjust to match your TV's resolution
BG_COLOR = (18, 18, 18)
FG_COLOR = (240, 240, 240)
ACCENT_COLOR = (100, 180, 255)
DIM_COLOR = (150, 150, 150)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

font_header = ImageFont.truetype(FONT_BOLD_PATH, 32)
font_section = ImageFont.truetype(FONT_BOLD_PATH, 31)
font_body = ImageFont.truetype(FONT_PATH, 19)
font_small = ImageFont.truetype(FONT_PATH, 16)

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        width = bbox[2] - bbox[0]
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]

    if current_line:
        lines.append(' '.join(current_line))

    return lines

def load_data():
    with open('dashboard_data.json') as f:
        return json.load(f)

def draw_section(draw, x, y, title, items, render_item, empty_msg="Nothing here"):
    draw.text((x, y), title, font=font_section, fill=ACCENT_COLOR)
    y += 55
    if not items:
        draw.text((x, y), empty_msg, font=font_small, fill=DIM_COLOR)
        y += 40
        return y
    for item in items:
        y = render_item(draw, x, y, item)
    return y

def render_event(draw, x, y, event):
    draw.text((x, y), event['start'][:16].replace('T', ' '), font=font_small, fill=DIM_COLOR)

    col_width = WIDTH // 3
    max_text_width = col_width - 220 - 40  # account for time offset + right margin

    lines = wrap_text(draw, event['summary'], font_body, max_text_width)

    for i, line in enumerate(lines):
        draw.text((x + 220, y + i * 34), line, font=font_body, fill=FG_COLOR)

    return y + max(42, len(lines) * 34 + 8)

def render_email(draw, x, y, email):
    draw.text((x, y), email['from'][:30], font=font_small, fill=DIM_COLOR)
    draw.text((x, y + 26), email['subject'][:60], font=font_body, fill=FG_COLOR)
    return y + 70

def render_task(draw, x, y, task):
    due = task.get('due')
    if due:
        due_str = due[:10]  # just the YYYY-MM-DD part
        draw.text((x, y), f"\u2022 {task['title']}", font=font_body, fill=FG_COLOR)
        draw.text((x, y + 26), due_str, font=font_small, fill=DIM_COLOR)
        return y + 60
    else:
        draw.text((x, y), f"\u2022 {task['title']}", font=font_body, fill=FG_COLOR)
        return y + 42

def main():
    data = load_data()
    img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Header
    now_str = datetime.now().strftime("%A, %B %d — %I:%M %p")
    draw.text((60, 40), now_str, font=font_header, fill=FG_COLOR)

    # Three columns: Calendar, Email, Tasks
    col_width = WIDTH // 3
    y_start = 160

    draw_section(draw, 60, y_start, "CALENDAR", data['events'], render_event, "No upcoming events")
    draw_section(draw, col_width + 60, y_start, "UNREAD EMAIL", data['emails'], render_email, "Inbox zero")
    draw_section(draw, 2 * col_width + 60, y_start, "TASKS", data['tasks'], render_task, "All done")

    # Footer — last updated
    fetched = data.get('fetched_at', '')
    draw.text((60, HEIGHT - 50), f"Updated: {fetched[:16].replace('T', ' ')}", font=font_small, fill=DIM_COLOR)

    img.save('dashboard.png')
    print("Saved dashboard.png")

if __name__ == '__main__':
    main()
