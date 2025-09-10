import pygame
import sys
import random
import json
import os

pygame.init()

# Ekran ayarları
WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2 Kişilik Arka Kamera Koşu")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 50)

# Yol ayarları
road_width = WIDTH * 2 // 3
road_left = WIDTH//2 - road_width//2
road_right = road_left + road_width
lane_count = 3
lane_w = road_width / lane_count
lanes_x = [int(road_left + lane_w*i + lane_w/2) for i in range(lane_count)]

# Oyuncu ayarları
p_w, p_h = 48, 100
lerp_speed = 0.35

# Engel ayarları
OB_BASE = 60
ob_speed = 10

# Ana menü yıldızları
stars = [{'x': random.randint(0, WIDTH), 'y': random.randint(-HEIGHT, 0), 'size': random.randint(2,5)} for _ in range(100)]
star_speed = 4

line_height = 30
line_offset = 0

# Global oyuncu isim ve renk
player1_name = "P1"
player2_name = "P2"
player1_color = (0,0,0)
player2_color = (255,255,255)

# Settings kaydı
settings_file = "settings.txt"
if os.path.exists(settings_file):
    try:
        with open(settings_file,"r") as f:
            data = json.load(f)
            player1_name = data.get("p1_name",player1_name)
            player2_name = data.get("p2_name",player2_name)
            player1_color = tuple(data.get("p1_color",player1_color))
            player2_color = tuple(data.get("p2_color",player2_color))
    except:
        pass

# Buton çizimi
def draw_button(text, x, y, w, h, color, hover_color, mouse_pos):
    rect = pygame.Rect(x, y, w, h)
    if rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, hover_color, rect)
    else:
        pygame.draw.rect(screen, color, rect)
    txt_surf = font.render(text, True, (255,255,255))
    screen.blit(txt_surf, (x + w//2 - txt_surf.get_width()//2, y + h//2 - txt_surf.get_height()//2))
    return rect

def draw_stars():
    for star in stars:
        pygame.draw.circle(screen, (255,255,255), (star['x'], star['y']), star['size'])
        star['y'] += star_speed
        if star['y'] > HEIGHT:
            star['y'] = random.randint(-100, -10)
            star['x'] = random.randint(0, WIDTH)
            star['size'] = random.randint(2,5)

def draw_road():
    global line_offset
    pygame.draw.rect(screen, (100,100,100), (road_left,0,road_width,HEIGHT))
    for i in range(1,lane_count):
        x = road_left + i*lane_w
        pygame.draw.line(screen, (255,255,255), (x,0), (x,HEIGHT), 6)
    for y in range(-line_height, HEIGHT, line_height*2):
        y_pos = y + line_offset
        pygame.draw.line(screen, (255,255,255), (road_left, y_pos), (road_right, y_pos), 4)
    pygame.draw.line(screen, (255,255,255), (road_left,0), (road_left,HEIGHT),8)
    pygame.draw.line(screen, (255,255,255), (road_right,0), (road_right,HEIGHT),8)
    line_offset += ob_speed
    if line_offset >= line_height*2: line_offset=0

def draw_lives(x, y, lives):
    txt = font.render(f"CAN: {lives}", True, (255,255,255))
    screen.blit(txt, (x, y))

# Ayarlar menüsü
def settings_menu():
    global player1_name, player2_name, player1_color, player2_color
    active_input = None
    running = True
    colors = [(0,0,0),(255,255,255),(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,0,255),(0,255,255)]
    selected_color = [player1_color, player2_color]

    # Ortalanmış konumlar
    p1_rect = pygame.Rect(WIDTH//2-200, HEIGHT//2 - 150, 400, 60)
    p2_rect = pygame.Rect(WIDTH//2-200, HEIGHT//2 + 50, 400, 60)

    while running:
        screen.fill((30,30,30))
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if p1_rect.collidepoint(mouse_pos):
                    active_input = "p1"
                elif p2_rect.collidepoint(mouse_pos):
                    active_input = "p2"
                for idx, c_rect in enumerate(color_rects1):
                    if c_rect.collidepoint(mouse_pos):
                        selected_color[0] = colors[idx]
                for idx, c_rect in enumerate(color_rects2):
                    if c_rect.collidepoint(mouse_pos):
                        selected_color[1] = colors[idx]

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                if active_input:
                    if event.key == pygame.K_BACKSPACE:
                        if active_input=="p1":
                            player1_name = player1_name[:-1]
                        else:
                            player2_name = player2_name[:-1]
                    elif len(event.unicode)==1 and event.unicode.isprintable():
                        if active_input=="p1" and len(player1_name)<5:
                            player1_name += event.unicode
                        elif active_input=="p2" and len(player2_name)<5:
                            player2_name += event.unicode
                    elif event.key == pygame.K_RETURN:
                        active_input=None

        # Input kutuları
        pygame.draw.rect(screen,(80,80,80),p1_rect)
        pygame.draw.rect(screen,(80,80,80),p2_rect)
        n1_surf = font.render(player1_name,True,(255,255,255))
        n2_surf = font.render(player2_name,True,(255,255,255))
        screen.blit(n1_surf,(p1_rect.x+10,p1_rect.y+10))
        screen.blit(n2_surf,(p2_rect.x+10,p2_rect.y+10))

        # Renk seçenekleri
        color_rects1=[]
        color_rects2=[]
        for i,c in enumerate(colors):
            r1 = pygame.Rect(p1_rect.x + i*60, p1_rect.y+80,50,50)
            pygame.draw.rect(screen,c,r1)
            color_rects1.append(r1)
            r2 = pygame.Rect(p2_rect.x + i*60, p2_rect.y+80,50,50)
            pygame.draw.rect(screen,c,r2)
            color_rects2.append(r2)
        player1_color = selected_color[0]
        player2_color = selected_color[1]

        back_btn = draw_button("GERİ", WIDTH-200, HEIGHT-100, 150,70,(150,50,50),(200,80,80),mouse_pos)
        if pygame.mouse.get_pressed()[0] and back_btn.collidepoint(mouse_pos):
            running=False

        p1_label = font.render("Player 1",True,(255,255,255))
        p2_label = font.render("Player 2",True,(255,255,255))
        screen.blit(p1_label,(p1_rect.x, p1_rect.y-40))
        screen.blit(p2_label,(p2_rect.x, p2_rect.y-40))

        pygame.display.flip()
        clock.tick(60)

    # Kaydet
    with open(settings_file,"w") as f:
        json.dump({
            "p1_name":player1_name,
            "p2_name":player2_name,
            "p1_color":player1_color,
            "p2_color":player2_color
        },f)

# Ana menü
def main_menu():
    while True:
        screen.fill((0,0,0))
        draw_stars()
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        # Menüyü sağ, orta, sol olarak yerleştir
        start_btn = draw_button("BAŞLA", WIDTH//2-150, 400, 300, 90, (50,150,50), (80,200,80), mouse_pos)
        settings_btn = draw_button("AYARLAR", WIDTH//2-150, 520, 300, 90, (50,50,150), (80,80,200), mouse_pos)
        quit_btn = draw_button("ÇIKIŞ", WIDTH//2-150, 640, 300, 90, (150,50,50), (200,80,80), mouse_pos)

        if pygame.mouse.get_pressed()[0]:
            if start_btn.collidepoint(mouse_pos):
                return
            elif settings_btn.collidepoint(mouse_pos):
                settings_menu()
            elif quit_btn.collidepoint(mouse_pos):
                pygame.quit()
                sys.exit()
        pygame.display.flip()
        clock.tick(60)

# Oyun döngüsü
def run_game():
    global line_offset, ob_speed
    p1_lane, p2_lane = 0, 2
    p1_x = lanes_x[p1_lane] - p_w//2
    p2_x = lanes_x[p2_lane] - p_w//2
    p_y = HEIGHT - p_h - 50
    invul1 = invul2 = 0
    p1_life = p2_life = 3
    obstacles = []
    spawn_timer = 0
    game_over = False
    winner = None
    p1_score = 0
    p2_score = 0
    ob_speed = 10

    while True:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        if not game_over:
            # Karakterler sağ, orta, sol pozisyonları arasında geçebilir
            if keys[pygame.K_a] and p1_lane > 0:
                p1_lane -= 1
            if keys[pygame.K_d] and p1_lane < lane_count-1:
                p1_lane += 1
            if keys[pygame.K_LEFT] and p2_lane > 0:
                p2_lane -= 1
            if keys[pygame.K_RIGHT] and p2_lane < lane_count-1:
                p2_lane += 1

        # x pozisyonunu yumuşat
        p1_x += (lanes_x[p1_lane]-p_w//2 - p1_x)*lerp_speed
        p2_x += (lanes_x[p2_lane]-p_w//2 - p2_x)*lerp_speed

        # Engel spawn 3 kademeli
        if not game_over:
            spawn_timer +=1
            total_score = p1_score + p2_score
            if total_score < 50:
                spawn_chance = 15
            elif total_score < 150:
                spawn_chance = 30
            else:
                spawn_chance = 50

            if spawn_timer > max(15, 25 - total_score//50):
                if random.randint(0,100) < spawn_chance:
                    lane = random.randint(0,lane_count-1)
                    obstacles.append({'lane':lane,'y':-50,'base':OB_BASE})
                spawn_timer =0

        # Engelleri güncelle
        for obs in obstacles[:]:
            obs['y'] += ob_speed
            t = max(0, min(1, obs['y']/HEIGHT))
            scale = 0.35 + 1.2*t
            size = int(obs['base']*scale)
            obs_x = lanes_x[obs['lane']] - size//2
            obs_rect = pygame.Rect(int(obs_x), int(obs['y']), size, size)
            p1_rect = pygame.Rect(int(p1_x), p_y, p_w, p_h)
            p2_rect = pygame.Rect(int(p2_x), p_y, p_w, p_h)

            if obs_rect.colliderect(p1_rect) and invul1==0 and not game_over:
                p1_life -= 1
                invul1 = 60
                obstacles.remove(obs)
                if p1_life <=0:
                    game_over = True
                    winner = f"{player2_name}" if p2_life>0 else "BERABERE"
            elif obs_rect.colliderect(p2_rect) and invul2==0 and not game_over:
                p2_life -=1
                invul2=60
                obstacles.remove(obs)
                if p2_life<=0:
                    game_over=True
                    winner = f"{player1_name}" if p1_life>0 else "BERABERE"
            elif obs['y']>HEIGHT:
                obstacles.remove(obs)
                p1_score +=1
                p2_score +=1
                ob_speed = 10 + total_score//10  # hız artışı

        if invul1>0: invul1-=1
        if invul2>0: invul2-=1

        # Çizimler
        screen.fill((0,0,0))
        draw_road()
        for obs in sorted(obstacles,key=lambda o: o['y']):
            t = max(0, min(1, obs['y']/HEIGHT))
            scale = 0.35 + 1.2*t
            size = int(obs['base']*scale)
            obs_x = lanes_x[obs['lane']]-size//2
            pygame.draw.rect(screen,(200,30,30),(int(obs_x),int(obs['y']),size,size))

        if invul1==0 or (invul1//6)%2==0:
            pygame.draw.rect(screen, player1_color,(int(p1_x),p_y,p_w,p_h))
        if invul2==0 or (invul2//6)%2==0:
            pygame.draw.rect(screen, player2_color,(int(p2_x),p_y,p_w,p_h))

        draw_lives(50,30,p1_life)
        draw_lives(WIDTH-200,30,p2_life)
        score_t1 = font.render(f"{player1_name} Skor: {p1_score}", True,(255,255,255))
        score_t2 = font.render(f"{player2_name} Skor: {p2_score}", True,(255,255,255))
        screen.blit(score_t1,(50,70))
        screen.blit(score_t2,(WIDTH-300,70))

        if game_over:
            over = font.render("OYUN BİTTİ",True,(255,80,80))
            screen.blit(over,(WIDTH//2-over.get_width()//2,HEIGHT//2-60))
            win = font.render(f"KAZANAN: {winner}",True,(255,255,255))
            screen.blit(win,(WIDTH//2-win.get_width()//2,HEIGHT//2))
            big_font = pygame.font.SysFont(None, 120)
            replay = big_font.render("TEKRAR BAŞLA", True, (255,255,255))
            screen.blit(replay,(WIDTH//2-replay.get_width()//2, HEIGHT//2+100))

            keys = pygame.key.get_pressed()
            if keys[pygame.K_e]:  # E tuşu ile direkt tekrar başla
                return True
            if keys[pygame.K_q]:  # Q ile ana menüye dön
                return False

        pygame.display.flip()

# Ana menü ve oyun döngüsü
while True:
    main_menu()
    run_game()
