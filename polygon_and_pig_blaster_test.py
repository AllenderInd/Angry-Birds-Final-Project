import pygame
from pygame.math import Vector2
from physics_objects import Circle, Wall, Polygon, UniformCircle, UniformPolygon
from contact import generate_contact, resolve_contact
from forces import Gravity, Spring, AirDrag
import itertools
import math
import random

# initialize pygame
pygame.init()
window = pygame.display.set_mode([1000, 750])

fps = 60
dt = 1/fps
clock = pygame.time.Clock()

time = 0
shotDelay = 12
timebeforeShot = 12
bullets = []
polygons = []
pigs = []

rectangle = [Vector2(-50,-10),Vector2(50,-10),Vector2(50,10),Vector2(-50,10)]
player = Polygon(offsets = [[0,-35],[25,0],[-25,0]], pos = (50,700), color = (255,0,0), angle = 0.5 * math.pi)
ground = Polygon(offsets = [[-500, 0],[500,0],[500,50],[-500,50]], pos = (500, 700), color = (0,255,0))
leftWall = Wall([-200,0], [-200,750], color=(255,255,255))
rightWall = Wall([1000,500], [1000,0], color=(255,255,255))
topWall = Wall([1000, -250], [0,-250], color=(255,255,255))

rectangle = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(500, 650), color = (255,0,0), density = 100)
rectangle2 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(550, 650), color = (255,0,0), density = 100)
rectangle3 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(540, 575), color = (0,255,0), density = 100, angle = 0.5 * math.pi)
triangle = UniformPolygon(offsets = [Vector2(-50,0), Vector2(0, -40), Vector2(50, 0)], pos = Vector2(520, 575), color = (0,0,255), density = 100)
pig1 = UniformCircle(density = 30, radius = 50, color = (0,255,0), pos = (400,645))

polygons.append(rectangle)
polygons.append(rectangle2)
polygons.append(rectangle3)
polygons.append(triangle)
pigs.append(pig1)


gravity = Gravity([0,980], objects_list = polygons)

running = True
while running:
    # EVENT loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        

    if pygame.key.get_pressed()[pygame.K_SPACE]:
        if timebeforeShot >= shotDelay:
            bullets.append(UniformCircle(density = 10, radius = 25, color = (255,255,0), pos = player.pos -(0,38), vel = (150, 0)))
            timebeforeShot = 0
    
    if player.pos.x < 25:
        player.pos.x = 25
    if player.pos.x > 975:
        player.pos.x = 975

    print(player.pos) # comment the comment commenting the comment
        
    player.vel = Vector2(0,0)
    if pygame.key.get_pressed()[pygame.K_UP]:
        player.vel -= Vector2(0, 150)
    if pygame.key.get_pressed()[pygame.K_DOWN]:
        player.vel += Vector2((0,150))

    for a, b in itertools.combinations(polygons, 2):
        c = generate_contact(a, b)
        resolve_contact(c, 1)

    for p in pigs:
        c = generate_contact(ground, p)
        resolve_contact(c)


    for p in polygons:
        c = generate_contact(p, ground)
        resolve_contact(c, restitution = 1)

    for p in polygons: ##bullet and polys
        for b in bullets:
            c = generate_contact(p, b)
            resolve_contact(c, restitution = 1)

    for p in polygons:
        p.clear_force()
    
    gravity.apply()


    for b in bullets:
        b.update(dt)

    for p in polygons:
        p.update(dt)

    player.update(dt)


    window.fill([47,155,233])

    for b in bullets:
        b.draw(window)

    ground.draw(window)

    for p in polygons:
        p.draw(window)

    player.draw(window)

    pygame.display.update()
    timebeforeShot += 1
    time += 1    

    clock.tick(fps)
