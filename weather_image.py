"""Bảng thời tiết ba cột để gửi dưới dạng ảnh Telegram."""
from collections import Counter
from datetime import timedelta
from io import BytesIO
import os
from PIL import Image, ImageDraw, ImageFont


def font(size):
    for path in (os.environ.get('WEATHER_FONT_PATH'),
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'DejaVuSans.ttf'):
        if path:
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    raise RuntimeError('Cần font tiếng Việt: cài fonts-dejavu-core hoặc đặt WEATHER_FONT_PATH.')


def weather_blocks(hourly, start):
    blocks = []
    for block in range(3):
        lower = (start + timedelta(hours=8*block)).timestamp()
        upper = lower + 8*3600
        indices = [i for i,t in enumerate(hourly['time']) if lower <= t < upper]
        previous_hour = [i for i,t in enumerate(hourly['time']) if lower < t <= upper]
        if len(indices) != 8 or len(previous_hour) != 8:
            raise ValueError('Thiếu dữ liệu cho khung 8 giờ.')
        temperatures = [hourly['temperature_2m'][i] for i in indices]
        winds = [hourly['wind_speed_10m'][i] for i in indices]
        code = Counter(hourly['weather_code'][i] for i in indices).most_common(1)[0][0]
        blocks.append(dict(code=code, temperature=(min(temperatures),max(temperatures)),
                           wind=(min(winds),max(winds)),
                           rain=max(hourly['precipitation_probability'][i] for i in previous_hour),
                           daytime=sum(hourly['is_day'][i] for i in indices) >= 4))
    return blocks


def render_weather_image(hourly, start, location_name, codes, demo=False):
    blocks = weather_blocks(hourly, start)
    img = Image.new('RGB', (1320,590), '#f3f6fb')
    draw = ImageDraw.Draw(img)
    def text(x,y,value,size=30,color='#20344e',width=390):
        while draw.textlength(value,font=font(size)) > width and size > 12:
            size -= 1
        draw.text((x,y),value,font=font(size),fill=color,anchor='mt')
    text(660,27,f'DỰ BÁO THỜI TIẾT 24 GIỜ ({location_name})',36,width=1230)
    end = start + timedelta(hours=24)
    text(660,83,f'{start:%d/%m %H:%M} → {end:%d/%m %H:%M} (UTC+7)',25,width=1230)
    draw.rounded_rectangle((30,135,1290,535),radius=20,fill='white',outline='#d7e0ed',width=2)
    draw.rounded_rectangle((31,136,1289,211),radius=19,fill='#203b61')
    draw.rectangle((31,180,1289,211),fill='#203b61')
    for x in (450,870):
        draw.line((x,136,x,534),fill='#d7e0ed',width=2)
    for y in (330,400,465):
        draw.line((31,y,1289,y),fill='#e6edf5',width=2)
    labels = ['07h–15h','15h–23h','23h–07h hôm sau']
    for n,block in enumerate(blocks):
        x = 240+n*420
        text(x,157,labels[n],31,'white')
        code = block['code']
        # Vẽ biểu tượng trực tiếp để không phụ thuộc font emoji của máy chạy bot.
        if code in (0,1,2):
            draw.ellipse((x-22,227,x+22,271),fill='#ffc857')
            if not block['daytime']:
                draw.ellipse((x-7,219,x+30,259),fill='white')
        if code != 0:
            draw.ellipse((x-35,247,x+3,274),fill='#a7bdd5')
            draw.ellipse((x-12,234,x+23,271),fill='#a7bdd5')
            draw.rounded_rectangle((x-31,252,x+36,276),radius=12,fill='#a7bdd5')
        if code in (45,48):
            draw.line((x-32,282,x+33,282),fill='#a7bdd5',width=3)
        elif code in (71,73,75,77,85,86):
            text(x,270,'* * *',20)
        elif code >= 51:
            for dx in (-20,0,20):
                draw.line((x+dx,278,x+dx-4,288),fill='#388ecb',width=3)
        text(x,294,codes.get(code,f'Mã thời tiết {code}'),27)
        lo,hi = block['temperature']
        text(x,350,f'{lo:g}–{hi:g} °C',34)
        text(x,418,f"Mưa: {block['rain']:.0f}%",29,'#217eae')
        lo,hi = block['wind']
        text(x,482,f'Gió: {lo:g}–{hi:g} km/h',27)
    text(660,552,'Số liệu minh họa' if demo else 'Mưa: xác suất cao nhất trong từng khung giờ',21,'#64758a',width=1230)
    out = BytesIO()
    # Bảng ít màu: PNG palette nhẹ hơn RGB, vẫn giữ nguyên độ phân giải.
    img = img.quantize(colors=256, dither=Image.Dither.NONE)
    img.save(out,format='PNG',optimize=True)
    return out.getvalue()
