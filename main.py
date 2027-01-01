import pygame
import sys
import time
import math

pygame.init()
screen = pygame.display.set_mode((1400, 800))
pygame.display.set_caption("Ideal Projectile Motion")

clock = pygame.time.Clock()
running = True
playing = False

dragging = False
offset_x = 0
offset_y = 0

font = pygame.font.Font(None, 36)
label_font = pygame.font.Font(None, 28)
input_boxes = {
    "vx": pygame.Rect(30, 45, 220, 42),
    "vy": pygame.Rect(300, 45, 220, 42),
    "angle": pygame.Rect(1080, 45, 220, 42),
}
velocity_inputs = {"vx": "0", "vy": "0", "angle": "0"}
active_field = None
input_error = ""
color_inactive = pygame.Color("lightskyblue3")
color_active = pygame.Color("dodgerblue2")

color_ball = (0, 0, 255)
x = 60
y = 120
radius = 20
trail_positions = []

v_y = 0 #int(input("intial vertical velocity (ex: 100)> "))
a_y = 300

v_x = 0 #int(input("intial horizontal velocity (ex: 100)> "))
a_x = 0
angle = 0


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if playing == False:
            if event.type == pygame.MOUSEBUTTONDOWN:
                clicked_field = next(
                    (name for name, box in input_boxes.items() if box.collidepoint(event.pos)),
                    None,
                )
                active_field = clicked_field

                if event.button == 1:
                    mouse_x, mouse_y = event.pos
                    distance = math.hypot(mouse_x - x, mouse_y - y)
                    
                    if clicked_field is None and distance <= radius:
                        dragging = True
                        offset_x = x - mouse_x
                        offset_y = y - mouse_y

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging:
                    mouse_x, mouse_y = event.pos
                    x = mouse_x + offset_x
                    y = mouse_y + offset_y

            if event.type == pygame.KEYDOWN:
                if active_field is not None:
                    if event.key == pygame.K_RETURN:
                        active_field = None
                    elif event.key == pygame.K_BACKSPACE:
                        velocity_inputs[active_field] = velocity_inputs[active_field][:-1]
                    elif event.unicode in "0123456789.-":
                        velocity_inputs[active_field] += event.unicode
                elif event.key == pygame.K_SPACE:
                    try:
                        angle = float(velocity_inputs["angle"])
                        angle_radians = math.radians(angle)
                        v_x = float(velocity_inputs["vx"]) * math.cos(angle_radians)
                        v_y = -float(velocity_inputs["vy"]) * math.sin(angle_radians)
                    except ValueError:
                        input_error = "Enter valid numbers for both velocities and the angle."
                    else:
                        input_error = ""
                        trail_positions.clear()
                        playing = True
            
    screen.fill((0, 0, 0))
    pygame.draw.line(screen, (255, 255, 255), (0, 0), (0, 800), 5)
    pygame.draw.line(screen, (255, 255, 255), (0, 800), (1400, 800), 5)
    for i in range(100, 801, 100):
        pygame.draw.line(screen, (255, 255, 255), (0, i), (10, i), 5)
    for i in range(100, 1401, 100):
        pygame.draw.line(screen, (255, 255, 255), (i, 800), (i, 790), 5)

    for name, label in (
        ("vx", "Horizontal velocity (px/s)"),
        ("vy", "Vertical velocity (px/s)"),
        ("angle", "Launch angle (degrees)"),
    ):
        box = input_boxes[name]
        editable = not playing
        is_active = active_field == name and editable
        text_color = (255, 255, 255) if editable else (150, 150, 150)
        border_color = color_active if is_active else color_inactive if editable else (100, 100, 100)

        screen.blit(label_font.render(label, True, text_color), (box.x, 12))
        pygame.draw.rect(screen, border_color, box, 2)
        text_surface = font.render(velocity_inputs[name], True, text_color)
        screen.blit(text_surface, (box.x + 8, box.y + 5))

    if input_error:
        error_surface = label_font.render(input_error, True, (255, 80, 80))
        screen.blit(error_surface, (30, 100))

    if playing == False:
        color_ball = (0, 0, 255)
        try:
            preview_vx = float(velocity_inputs["vx"]) * math.cos(math.radians(float(velocity_inputs["angle"])))
            preview_vy = float(velocity_inputs["vy"]) * math.sin(math.radians(float(velocity_inputs["angle"])))
        except ValueError:
            preview_vx = preview_vy = 0

        preview_speed = math.hypot(preview_vx, preview_vy)
        if preview_speed > 0:
            line_length = 100
            end_x = round(x + line_length * preview_vx / preview_speed)
            end_y = round(y - line_length * preview_vy / preview_speed)
            pygame.draw.line(screen, (255, 255, 255), (round(x), round(y)), (round(x + line_length), round(y)), 1)
            pygame.draw.line(screen, (255, 200, 0), (round(x), round(y)), (end_x, end_y), 3)

        
    
    dt = clock.tick(60) / 1000
    if playing:
        color_ball = (0, 255, 0)

        y += (v_y*dt + 0.5*a_y*(dt**2))
        v_y += (a_y*dt)

        x += (v_x*dt + 0.5*a_x*(dt**2))

        trail_positions.append((round(x), round(y)))

        if y >= 780:
            y=780
            v_y=0
            playing = False

    for position in trail_positions:
        pygame.draw.circle(screen, (255, 255, 255), position, 2)

    pygame.draw.circle(screen, color_ball, (round(x), round(y)), radius) #ball

    pygame.display.flip()

pygame.quit()
sys.exit()
