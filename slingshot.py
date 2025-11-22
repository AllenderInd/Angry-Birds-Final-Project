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

ground = UniformPolygon(density = 1000000, offsets = ground_offsets, color = (47,233,47), pos = Vector2(0,height))

slingshot = Polygon(slingshot_offsets, color = (179,116,54), pos = (200,700))

bird = UniformCircle(density = 2, radius = 15, color = (233,31,31), pos = slingshot.pos)

# set forces
forces = []

pairs = []
pairs.append([bird, slingshot])
tension = Spring(pairs_list = pairs, stiffness = 10, damping = 10, natural_length = 1, window = window)
gravity = Gravity(objects_list = objects, acc = (0,100))
forces.append(gravity)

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
        forces.remove(tension)
        objects.append(bird)
        gravity = Gravity(objects_list = objects, acc = (0,150))
        drag = AirDrag(objects_list = objects, dragCoefficient = 0.47, airDensity = 1.225, windVel = Vector2(0,0))

    if stage == RESOLVING_SHOT:
        if frameCounter % 10 == 0:
            trail.append(Circle(radius = 5, color = (255, 255, 255), pos = bird.pos))
        if bird.pos.x < -bird.radius or bird.pos.x > bird.radius + width:
            objects.remove(bird)
            bird.pos = slingshot.pos
            bird.vel = (0,0)
            stage = PLANNING_SHOT

    # PHYSICS
    for obj in objects:
        obj.clear_force()

    bird.clear_force()

    if stage == RELEASING_SHOT:
        for force in forces:
            force.apply()

    # Contacts
    if stage == RESOLVING_SHOT:
        c = contact.generate_contact(bird, ground)
        print(c.overlap())
        if contact.resolve_contact(c, restitution = 0.1, friction = 0.7):
            pass
        else:
            gravity.apply()
            drag.apply()

    # update objects
    bird.update(dt)

    # draw objects
    ground.draw(window)
    slingshot.draw(window)

    for obj in trail:
        obj.draw(window)

    bird.draw(window)
    if stage == AIMING_SHOT or stage == RELEASING_SHOT:
        tension.draw()

    # update the display
    pygame.display.update()
    frameCounter += 1

    # delay for correct timing
    clock.tick(fps)