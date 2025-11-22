import pygame
from pygame.math import Vector2
from physics_objects import Circle, Wall, Polygon, UniformCircle, UniformPolygon
from contact import generate_contact, resolve_contact
import itertools
import math
import random
from forces import Gravity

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

rectangle = [Vector2(-50,-10),Vector2(50,-10),Vector2(50,10),Vector2(-50,10)]
player = Polygon(offsets = [[0,-35],[25,0],[-25,0]], pos = (50,700), color = (255,0,0), angle = 0.5 * math.pi)
ground = UniformPolygon(density = 1000000, offsets = [Vector2(-400, 0),Vector2(400,0),Vector2(400,50),Vector2(-400,50)], pos = Vector2(500, 700), color = (0,255,0))
leftWall = Wall([-200,0], [-200,750], color=(255,255,255))
rightWall = Wall([1000,500], [1000,0], color=(255,255,255))
topWall = Wall([1000, -250], [0,-250], color=(255,255,255))

rectangle = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(500, 660), color = (255,0,0), density = 100, angle = math.pi, isResting = False)
rectangle2 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(580, 648), color = (255,0,0), density = 100, angle = math.pi, isResting = False)
rectangle3 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(520, 580), color = (0,255,0), density = 100, angle = 0.5 * math.pi)
triangle = UniformPolygon(offsets = [Vector2(-50,0), Vector2(0, -40), Vector2(50, 0)], pos = Vector2(500, 575), color = (0,0,255), density = 10)

polygons.append(rectangle)
polygons.append(rectangle2)
polygons.append(rectangle3)
polygons.append(triangle)

#pigs need to die when they take 

# Forces
forces = []

gravity = Gravity(objects_list = polygons, acc = (0,100))
forces.append(gravity)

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

    ground.vel = Vector2(0,0)
        
    player.vel = Vector2(0,0)
    if pygame.key.get_pressed()[pygame.K_UP]:
        player.vel -= Vector2(0, 150)
    if pygame.key.get_pressed()[pygame.K_DOWN]:
        player.vel += Vector2((0,150))

    # Forces
    for p in polygons:
        p.clear_force()
        if p.vel.magnitude() < 2 and abs(p.avel) < 0.001:
            p.isResting = True

    printR = True
    for p in polygons:
        if not p.isResting:
            printR = False
    print(printR)

    for force in forces:
        force.apply()

    for p in polygons: # bullet and polys
        for b in bullets:
            c = generate_contact(p, b)
            resolve_contact(c, restitution = 1)
        c = generate_contact(p, ground)
        resolve_contact(c, 0)

    for a, b in itertools.combinations(polygons, 2):
        c = generate_contact(a, b)
        resolve_contact(c, 0)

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