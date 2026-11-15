"""Tạo ảnh mẫu ba cột, không gửi Telegram."""
from datetime import datetime, timedelta
from pathlib import Path
from bot_main import VIETNAM, WEATHER_CODES
from weather_image import render_weather_image


def sample_data():
    start = datetime(2026,11,15,7,tzinfo=VIETNAM)
    hourly = dict(time=[int((start+timedelta(hours=i)).timestamp()) for i in range(25)],
                  temperature_2m=[24,25,26,27,28,29,28,27]+[27,26,25,24,23,22,23,24]+[23,22,21,20,21,22,22,21]+[22],
                  weather_code=[1]*8+[61]*8+[0]*9,
                  wind_speed_10m=[5,6,7,8,9,10,11,12]+[4,5,6,7,8,9,10,8]+[3,4,5,6,7,6,5,4]+[3],
                  precipitation_probability=[0]+[10]*8+[65]*8+[5]*8,
                  is_day=[1]*8+[0]*17)
    return start,hourly


if __name__ == '__main__':
    start,hourly = sample_data()
    path = Path(__file__).parent/'previews'/'weather_table.png'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(render_weather_image(hourly,start,'Hà Nội',WEATHER_CODES,demo=True))
    print(path)
