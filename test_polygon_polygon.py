import pygame
from physics_objects import Polygon
from contact import generate_contact, resolve_contact

# initialize pygame and open window
pygame.init()
width, height = 800, 600
window = pygame.display.set_mode([width, height])

# set timing stuff
fps = 60
dt = 1/fps
clock = pygame.time.Clock()

# set objects
objects = [] 

offsets =[
        [0,0],
        [200,0],
        [300,100],
        [100,300],
        [0,100]
    ]

objects.append(Polygon(offsets=offsets, pos=[250,150], color=[255,0,0], avel=0))
polygon = Polygon(mass=1, offsets=[(0,-100), (75,-25), (-25,25)], color=[0,0,255], width=2)

# game loop
running = True
while running:
    # EVENT loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # set the position of the hovering polygon to the mouse position
    polygon.set_pos(pygame.mouse.get_pos())
    
    # collisions
    overlap = False
    contacts = []

    # check for contact with any other objects
    for obj in objects:
        c = generate_contact(polygon, obj)
        if c.overlap() > 0:
            overlap = True
            contacts.append(c)

    # DRAW section
    # clear the screen
    if overlap:
        window.fill([255,255,0])
    else:
        window.fill([255,255,255])

    # draw objects
    for o in objects:
        o.update(dt)
        o.draw(window)
    polygon.draw(window)

    # draw where the polygon would go after each contact is resolved
    for c in contacts:
        if c.overlap() > 0:
            pos = polygon.pos
            vel = polygon.vel
            resolve_contact(c)
            w = polygon.width
            polygon.width = 1
            polygon.draw(window)
            polygon.width = w
            pygame.draw.circle(window, (0,0,0), c.point(), 5, 0)  # draw the contact point
            polygon.pos = pos
            polygon.vel = vel

    # update the display
    pygame.display.update()

    # delay for correct timing
    clock.tick(fps)
