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
birds = 3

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

board1 = UniformPolygon(offsets = [Vector2(-10,-50), Vector2(10,-50), Vector2(10,50), Vector2(-10,50)], pos = Vector2(500, 725), color = (179,116,54), density = 4, angle = math.pi)

pig1 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = ground.pos - (350,70), tag = "pig")
pig2 = UniformCircle(density = 2, radius = 20, color = (31,116,31), pos = board1.pos - (0,70), tag = "pig")

objects.append(board1)
objects.append(pig1)
objects.append(pig2)

pigs.append(pig1)
pigs.append(pig2)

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

    if stage == RESOLVING_SHOT:
        reset = True
        pigsRemaining = False
        for obj in objects:
            if not obj.isResting:
                reset = False
            if obj.tag == "deadPig":
                objects.remove(obj)
            if obj.tag == "pig":
                pigsRemaining = True
        
        if reset:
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