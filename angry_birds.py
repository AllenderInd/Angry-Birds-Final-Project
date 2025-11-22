import pygame
from pygame.constants import MOUSEBUTTONDOWN, MOUSEBUTTONUP
from pygame.math import Vector2
import itertools
import math
from physics_objects import Circle, Polygon, UniformCircle, UniformPolygon
from forces import Gravity, Spring, AirDrag
import contact

# initialize pygame
pygame.init()
width, height = 1800, 900
window = pygame.display.set_mode([width, height])
myfont = pygame.font.SysFont('Comic Sans MS', 120)

# set timing stuff
fps = 60
frameCounter = 0
dt = 1/fps
clock = pygame.time.Clock()

# stages
PLANNING_SHOT = 0
AIMING_SHOT = 1
RELEASING_SHOT = 2
RESOLVING_SHOT = 3
SCORING_ROUND = 4

# game stats
stage = PLANNING_SHOT
birds = 5

# set objects
objects = []
pigs = []
trail = []

ground_offsets = [
    Vector2(0,-100),
    Vector2(width,-100),
    Vector2(width,0),
    Vector2(0,0)
]

slingshot_offsets = [
    [10,0],
    [10,100],
    [-10,100],
    [-10,0]
]

rectangle = [
    Vector2(-10,-50),
    Vector2(10,-50),
    Vector2(10,50),
    Vector2(-10,50)
]

ground = UniformPolygon(density = 1000000, offsets = ground_offsets, color = (47,233,47), pos = Vector2(0,height))

slingshot = Polygon(slingshot_offsets, color = (179,116,54), pos = (200,700))

bird = UniformCircle(density = 4.5, radius = 10, color = (233,31,31), pos = slingshot.pos)

#house
rectangle = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1100, 695), color = (179,116,54), density = 4, angle = math.pi, isResting = False)
rectangle2 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1180, 690), color = (179,116,54), density = 4, angle = math.pi, isResting = False)
rectangle3 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1117, 665), color = (179,116,54), density = 4, angle = 0.5 * math.pi)
triangle = UniformPolygon(offsets = [Vector2(-50,0), Vector2(0, -40), Vector2(50, 0)], pos = Vector2(1100, 685), color = (179,116,54), density = 4)

#tower
rectangle4 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1500, 695), color = (179,116,54), density = 12, angle = math.pi, isResting = False)
rectangle5 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1580, 695), color = (179,116,54), density = 12, angle = math.pi, isResting = False)
rectangle6 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1517, 665), color = (179,116,54), density = 12, angle = 0.5 * math.pi)

rectangle7 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1490, 552), color = (179,116,54), density = 10, angle = math.pi, isResting = False)
rectangle8 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1575, 548), color = (179,116,54), density = 10, angle = math.pi, isResting = False)
rectangle9 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1517, 528), color = (179,116,54), density = 10, angle = 0.5 * math.pi)

rectangle10 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1490, 427), color = (179,116,54), density = 8, angle = math.pi, isResting = False)
rectangle11 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1570, 427), color = (179,116,54), density = 8, angle = math.pi, isResting = False)
rectangle12 = UniformPolygon(offsets = [Vector2(-10,-250), Vector2(10,-250), Vector2(10,250), Vector2(-10,250)], pos = Vector2(1517, 425), color = (179,116,54), density = 8, angle = 0.5 * math.pi)

rectangle17 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1340, 327), color = (179,116,54), density = 8, angle = math.pi, isResting = False)
rectangle18 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1720, 307), color = (179,116,54), density = 8, angle = math.pi, isResting = False)

rectangle13 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1490, 327), color = (179,116,54), density = 6, angle = math.pi, isResting = False)
rectangle14 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(1570, 307), color = (179,116,54), density = 6, angle = math.pi, isResting = False)
rectangle15 = UniformPolygon(offsets = [Vector2(-10,-200), Vector2(10,-200), Vector2(10,200), Vector2(-10,200)], pos = Vector2(1517, 305), color = (179,116,54), density = 6, angle = 0.5 * math.pi)

rectangle16 = UniformPolygon(offsets = [Vector2(-30,-120), Vector2(30,-120), Vector2(30,120), Vector2(-30,120)], pos = Vector2(1300, 643), color = (100,100,100), density = 800, angle = math.pi, isResting = False)
rectangle19 = UniformPolygon(offsets = [Vector2(-30,-140), Vector2(30,-140), Vector2(30,200), Vector2(-30,200)], pos = Vector2(1700, 543), color = (100,100,100), density = 100, angle = math.pi, isResting = False)

objects.append(rectangle)
objects.append(rectangle2)
objects.append(rectangle3)
objects.append(triangle)

objects.append(rectangle4)
objects.append(rectangle5)
objects.append(rectangle6)
objects.append(rectangle7)
objects.append(rectangle8)
objects.append(rectangle9)
objects.append(rectangle10)
objects.append(rectangle11)
objects.append(rectangle12)
objects.append(rectangle13)
objects.append(rectangle14)
objects.append(rectangle15)
objects.append(rectangle16)
objects.append(rectangle17)
objects.append(rectangle18)
objects.append(rectangle19)


pig1 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = Vector2(1100, 775), tag = "pig")
pig2 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = Vector2(1375, 775), tag = "pig")
pig3 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = Vector2(1500, 670), tag = "pig")
pig4 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = Vector2(1375, 420), tag = "pig")

objects.append(pig1)
objects.append(pig2)
objects.append(pig3)
objects.append(pig4)

pigs.append(pig1)
pigs.append(pig2)
pigs.append(pig3)
pigs.append(pig4)

# set forces
forces = []

pairs = []
pairs.append([bird, slingshot])
tension = Spring(pairs_list = pairs, stiffness = 10, damping = 10, natural_length = 1, window = window)
gravity = Gravity(objects_list = objects, acc = (0,150))

# game loop
running = True
while running:
    # EVENT loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == MOUSEBUTTONDOWN and event.button == 1 and stage == PLANNING_SHOT:
            stage = AIMING_SHOT
        if event.type == MOUSEBUTTONUP and event.button == 1 and stage == AIMING_SHOT:
            stage = RELEASING_SHOT
            tension = Spring(pairs_list = pairs, stiffness = 50000, damping = 0, natural_length = 0, window = window)
            forces.append(tension)
            trail = []

    # DRAW section
    # clear the screen
    window.fill([47,155,233])

    if stage == AIMING_SHOT:
        if Vector2.magnitude(pygame.mouse.get_pos() - slingshot.pos) < 85:
            bird.pos = pygame.mouse.get_pos()
        else:
            bird.pos = slingshot.pos + Vector2.normalize(pygame.mouse.get_pos() - slingshot.pos) * 85
    
    if stage == RELEASING_SHOT and Vector2.dot(bird.vel - slingshot.vel, (bird.pos - slingshot.pos).normalize()) > 0:
        stage = RESOLVING_SHOT
        frameCounter = 0
        leaveTrail = True
        forces.remove(tension)
        objects.append(bird)
        gravity = Gravity(objects_list = objects, acc = (0,150))
        drag = AirDrag(objects_list = [bird], dragCoefficient = 0.47, airDensity = 1.225, windVel = Vector2(0,0))

    if stage == RESOLVING_SHOT:
        if frameCounter % 10 == 0 and leaveTrail:
            trail.append(Circle(radius = 5, color = (255, 255, 255), pos = bird.pos))
        if bird.pos.x < -bird.radius or bird.pos.x > bird.radius + width:
            bird.isResting = True

    # PHYSICS
    for obj in objects:
        obj.clear_force()
        if obj.vel.magnitude() < 3 and abs(obj.avel) < 0.003 and not obj.tag == "pig":
            obj.isResting = True

    for obj in objects:
        if obj.tag == "deadPig":
                objects.remove(obj)

    if stage == RESOLVING_SHOT:
        reset = True
        pigsRemaining = False
        for obj in objects:
            if not obj.isResting:
                reset = False
            if obj.tag == "pig":
                pigsRemaining = True
        
        if reset or frameCounter >= 600:
            if birds > 1 and pigsRemaining:
                stage = PLANNING_SHOT
                objects.remove(bird)
                bird.pos = slingshot.pos
                bird.vel = (0,0)
                bird.isResting = False
                birds -= 1
            else:
                stage = SCORING_ROUND

    if not bird in objects:
        bird.clear_force()

    gravity.apply()

    if stage == RELEASING_SHOT:
        tension.apply()

    # Contacts
    if stage == RESOLVING_SHOT:
        c = contact.generate_contact(bird, ground)
        if contact.resolve_contact(c, restitution = 0.1, friction = 0.7):
            leaveTrail = False
            bird.vel *= 0.9
            if bird.vel.magnitude() < 3:
                bird.isResting = True
        else:
            drag.apply()

    for obj in objects: # bullet and polys
        c = contact.generate_contact(obj, ground)
        contact.resolve_contact(c, 0)
        if obj in pigs:
            obj.vel *= 0.9
            if obj.vel.magnitude() < 3:
                obj.isResting = True

    for a, b in itertools.combinations(objects, 2):
        c = contact.generate_contact(a, b)
        if contact.resolve_contact(c, 0):
            if a == bird or b == bird:
                leaveTrail = False
                if a.tag == "pig":
                    objects.remove(a)
                elif b.tag == "pig":
                    objects.remove(b)
                bird.avel = 0
                if bird.vel.magnitude() < 3:
                    bird.isResting = True

    # update objects
    for obj in objects:
        obj.update(dt)

    if not bird in objects:
        bird.update(dt)

    # draw objects
    ground.draw(window)
    slingshot.draw(window)

    for obj in trail:
        obj.draw(window)

    for obj in objects:
        obj.draw(window)

    if not bird in objects:
        bird.draw(window)

    if stage == AIMING_SHOT or stage == RELEASING_SHOT:
        tension.draw()

    for i in range(birds - 1):
        pygame.draw.circle(window, (233,31,31), (i * 30 + 60, ground.pos.y), 10)

    if stage == SCORING_ROUND:
        if pigsRemaining:
            main_text = "Game Over"
            text_color = (255,0,0)
        else:
            main_text = "You Win!"
            text_color = (0,255,0)
        main_surface = myfont.render(main_text, False, text_color)
        window.blit(main_surface, (600,400))

    # update the display
    pygame.display.update()
    frameCounter += 1

    # delay for correct timing
    clock.tick(fps)