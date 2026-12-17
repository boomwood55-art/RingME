"""Generate 2D textures for the DrLi3d workshop scene."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"

# --- teal self-healing cutting mat (60 x 45 cm) -> 2400 x 1800
W, H = 2400, 1800
img = Image.new("RGB", (W, H), (46, 140, 138))
d = ImageDraw.Draw(img)
step = 40  # 1 cm
for i in range(0, W, step):
    d.line([(i, 0), (i, H)], fill=(80, 170, 165) if i % 400 else (120, 200, 195), width=2 if i % 400 else 4)
for j in range(0, H, step):
    d.line([(0, j), (W, j)], fill=(80, 170, 165) if j % 400 else (120, 200, 195), width=2 if j % 400 else 4)
for k in range(-H, W, 160):  # 45 degree guide lines
    d.line([(k, H), (k + H, 0)], fill=(70, 158, 154), width=2)
f = font("Inter-Bold.otf", 34)
for i in range(1, 60):
    d.text((i * step + 4, 6), str(i), fill=(150, 215, 210), font=font("Inter-Bold.otf", 18))
d.text((80, H - 90), "ESD SAFE WORK AREA  ·  DRLI3D LAB", fill=(170, 225, 220), font=f)
d.rectangle([0, H - 26, W, H], fill=(235, 205, 40))
img = img.filter(ImageFilter.GaussianBlur(0.6))
# subtle grain
px = img.load()
rnd = random.Random(1)
for _ in range(200000):
    x, y = rnd.randrange(W), rnd.randrange(H)
    r, g, b = px[x, y]; n = rnd.randint(-8, 8)
    px[x, y] = (max(0, r + n), max(0, g + n), max(0, b + n))
img.save(f"{OUT}/mat.png")

# --- monitor wallpaper (16:9) with DrLi3d branding
W, H = 1920, 1080
img = Image.new("RGB", (W, H), (14, 24, 48))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(14 + 20 * t), int(26 + 30 * t), int(60 + 40 * t)))
d.rounded_rectangle([140, 300, 300, 460], 36, fill=(255, 106, 26))
d.text((178, 318), "D", fill="white", font=font("Inter-Black.otf", 120))
d.text((340, 290), "DrLi3d", fill="white", font=font("InterDisplay-Black.otf", 190))
d.text((350, 500), "BUILD  ·  CODE  ·  FLY", fill=(255, 120, 40), font=font("Inter-Black.otf", 64))
d.text((350, 620), "INSIDE THE CIRCUIT", fill=(150, 170, 210), font=font("Inter-Bold.otf", 44))
img.save(f"{OUT}/monitor.png")

# --- laptop screen with code editor
W, H = 1600, 1000
img = Image.new("RGB", (W, H), (24, 26, 33))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 44], fill=(38, 40, 50))
d.rectangle([0, 44, 260, H], fill=(30, 32, 40))
mf = ImageFont.truetype(MONO, 26)
code = """#include <Wire.h>
#include <MPU6050.h>
MPU6050 imu;
float Kp = 21.0, Ki = 140.0, Kd = 0.8;
float angle, target = 0.0, integral;

void setup() {
  Wire.begin();
  imu.initialize();
  motors.begin(PWM_A, PWM_B);
}

void loop() {
  angle = imu.getPitch();
  float err = target - angle;
  integral += err * dt;
  float out = Kp*err + Ki*integral
            - Kd*imu.getGyroY();
  motors.drive(out, out);   // catch it!
  delay(2);                 // ~500 Hz
}"""
cols = [(198, 120, 221), (97, 175, 239), (152, 195, 121), (229, 192, 123), (171, 178, 191)]
y = 70
for n, line in enumerate(code.split("\n")):
    d.text((280, y), f"{n+1:>2}", fill=(90, 95, 110), font=mf)
    c = cols[0] if line.startswith("#") or line.startswith("void") else cols[(n * 3) % 5]
    d.text((340, y), line, fill=c, font=mf)
    y += 40
for i in range(14):
    d.text((20, 70 + i * 40), ["src", "main.ino", "pid.h", "imu.cpp", "motors.cpp", "ble.cpp", "lib", "build", "README", "data", "test", "docs", ".gitignore", "platformio"][i], fill=(140, 145, 160), font=ImageFont.truetype(MONO, 22))
img.save(f"{OUT}/laptop.png")

# --- ESP32 module shield label
img = Image.new("RGB", (512, 400), (200, 203, 208))
d = ImageDraw.Draw(img)
d.text((40, 60), "ESP32-WROOM", fill=(40, 40, 45), font=font("Inter-Black.otf", 52))
d.text((40, 140), "WiFi + BT  2.4GHz", fill=(60, 60, 65), font=font("Inter-Bold.otf", 34))
d.text((40, 210), "FCC ID: 2AC7Z", fill=(80, 80, 85), font=font("Inter-Bold.otf", 30))
d.rectangle([40, 290, 160, 350], outline=(60, 60, 65), width=5)
img.save(f"{OUT}/esp_label.png")

# --- generic silkscreen text for small boards
def board(name, bg, label, sub):
    img = Image.new("RGB", (512, 512), bg)
    d = ImageDraw.Draw(img)
    for x in range(30, 512, 51):
        for yy in (22, 490):
            d.ellipse([x - 12, yy - 12, x + 12, yy + 12], fill=(215, 175, 80))
            d.ellipse([x - 5, yy - 5, x + 5, yy + 5], fill=(30, 30, 30))
    d.text((40, 190), label, fill="white", font=font("Inter-Black.otf", 64))
    d.text((40, 280), sub, fill=(230, 230, 230), font=font("Inter-Bold.otf", 34))
    img.save(f"{OUT}/{name}.png")
board("driver", (175, 30, 35), "TB6612", "MOTOR DRIVER")
board("mpu", (25, 70, 160), "MPU-6050", "GY-521  ·  GYRO")
board("esp_pcb", (20, 45, 130), "", "")

# --- perfboard (green, copper pads)
img = Image.new("RGB", (1024, 1024), (36, 120, 60))
d = ImageDraw.Draw(img)
p = 1024 // 24
for i in range(24):
    for j in range(24):
        cx, cy = i * p + p // 2, j * p + p // 2
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(205, 160, 75))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(15, 20, 15))
img.save(f"{OUT}/perf.png")

# --- battery wrap
img = Image.new("RGB", (1024, 256), (30, 90, 200))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 1024, 30], fill=(20, 60, 150))
d.text((60, 70), "3.7V  Li-ion  2000mAh", fill="white", font=font("Inter-Black.otf", 72))
d.text((60, 170), "18650   ·   DrLi3d", fill=(200, 220, 255), font=font("Inter-Bold.otf", 40))
img.save(f"{OUT}/battery.png")
print("ok")
