import pygame
import math
from pygame.math import Vector2

pygame.init()

class Particle:
    def __init__(self, mass = math.inf, pos = (0,0), vel = (0,0), angle = 0, avel = 0, torque = 0, momi = 1, isResting = False):
        self.mass = mass
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.angle = angle
        self.avel = avel
        self.torque = torque
        self.momi = momi
        self.isResting = isResting
        self.clear_force() #calling clear_force which belongs to our object "self"

    def clear_force(self):
        self.force = Vector2(0,0)
    def add_force(self, force, point = None):
        self.force += Vector2(force)
        if point is not None:
            self.torque += (point - self.pos).cross(force)/self.momi
    def set_pos(self, pos):
        self.pos = Vector2(pos)
    def delta_pos(self, delta):
        self.pos += Vector2(delta)
    def clear_torque(self):
        self.torque = 0
    def add_torque(self, force):
        self.torque += force
    def impulse(self, impulse, point=None):
        self.vel += Vector2(impulse/self.mass)
        if self.tag == "pig":
            print("Pig Hit")
            print(impulse.magnitude())
            if impulse.magnitude() >= 100000:
                self.tag = "deadPig"
        if point is not None:
            self.avel += (point - self.pos).cross(impulse)/(self.momi*8)


    def update(self, dt):
        #first update velocity using current force
        self.vel += (self.force / self.mass) * dt

        #second update position using the new velocity
        if not self.isResting:
            self.pos += self.vel * dt # += becasue it is delta position
            self.avel += (self.torque / self.momi) * dt
            self.angle += self.avel * dt
        else:
            self.vel = Vector2(0,0)
            self.avel = 0

class Circle(Particle):
    def __init__(self, radius = 10, color = (255,255,255), width = 0, isResting = False, **kwargs): #**kwargs are mass, vel, pos, and any other keyword arguments
        self.radius = radius
        self.color = color
        self.width = width
        super().__init__(isResting = isResting, **kwargs)
        self.contact_type = "circle"

    def draw(self, window):
        pygame.draw.circle(window, self.color, self.pos, self.radius, self.width) #pos is the center position of the circle
        #pygame.draw.line(window, [255, 255, 255], self.pos, self.pos + self.radius * Vector2(0,1).rotate_rad(self.angle))

class Wall(Particle):
    def __init__(self, point1 = (0,0), point2 = (0,0), color = (0,0,0), width = 1, **kwargs):
        self.point1 = Vector2(point1)
        self.point2 = Vector2(point2)
        self.normal = (self.point1 - self.point2).rotate(90).normalize()
        self.color = color
        self.width = width
        super().__init__(**kwargs)
        self.contact_type = "wall"

    def draw(self, window):
        pygame.draw.line(window, self.color, self.point1, self.point2)

class Polygon(Particle):
    def __init__(self, offsets = [], color = (0,0,0), width = 0, isResting = False, **kwargs):
        self.offsets = [Vector2(offsets[i]) for i in range(len(offsets))]
        self.local_normals = [(self.offsets[i] - self.offsets[i - 1]).rotate(-90).normalize() for i in range(len(offsets))]
        self.color = color
        self.width = width
        self.contact_type = "polygon"
        super().__init__(isResting = isResting, **kwargs)
        self.update_polygon()

    def set_pos(self, pos):
        super().set_pos(pos)
        self.update_polygon()

    def update(self, dt):
        super().update(dt)
        self.update_polygon()

    def delta_pos(self, delta):
        super().delta_pos(delta)
        self.update_polygon()

    def update_polygon(self):
        sin = math.sin(self.angle)
        cos = math.cos(self.angle)

        self.points = [Vector2(cos*self.offsets[i].x - sin*self.offsets[i].y, sin*self.offsets[i].x + cos*self.offsets[i].y) + self.pos for i in range(len(self.offsets))]

        self.normals = [Vector2(cos*self.local_normals[i].x - sin*self.local_normals[i].y, sin*self.local_normals[i].x + cos*self.local_normals[i].y) for i in range(len(self.local_normals))]
        
    def draw(self, window):
        pygame.draw.polygon(window, self.color, self.points)
        # [pygame.draw.line(window, self.color, self.points[i], 
        #                      self.points[i] + 50 * self.normals[i])
        #                      for i in range(len(self.offsets))]
        # pygame.draw.circle(window, (0,0,0), self.pos, 5)

class UniformCircle(Circle):
    def __init__(self, density, radius, color = (0,0,0), isResting = False, tag = "", **kwargs):
        # calculate mass and moment of inertia
        mass = density * radius**2 * math.pi
        momi = 0.5 * mass * radius**2
        self.tag = tag
        super().__init__(mass=mass, radius = radius, momi=momi, color = color, isResting = isResting, **kwargs)


class UniformPolygon(Polygon):
    def __init__(self, density, offsets=[], pos=[0,0], angle=0, shift=True, color = (0,0,0), isResting = False, tag = "", **kwargs):
        # Calculate mass, moment of inertia, and center of mass
        # by looping over all "triangles" of the polygon
        total_mass = 0
        total_momi = 0
        com_numerator = Vector2()
        self.tag = tag

        for i in range(len(offsets)):
            # triangle mass
            mass = density * 0.5 * offsets[i - 1].cross(offsets[i])
            # triangle moment of inertia
            momi = (mass/6)*(Vector2.magnitude_squared(offsets[i -1]) + Vector2.magnitude_squared(offsets[i]) + (offsets[i - 1].dot(offsets[i])))
            # triangle center of mass
            com = (offsets[i - 1] + offsets[i])/3

            # add to total mass
            total_mass += mass
            # add to total moment of inertia
            total_momi += momi
            # add to center of mass numerator
            com_numerator += mass * com

        # calculate total center of mass by dividing numerator by denominator (total mass)
        com = com_numerator / total_mass

        if shift:
            # Shift offsets by com
            for i in range(len(offsets)):
                offsets[i] -= com
            # shift pos
            pos = pos.rotate(angle) + com
            # Use parallel axis theorem to correct the moment of inertia
            total_momi -= total_mass * com.magnitude()**2

        # Then call super().init() with those correct values
        super().__init__(mass=total_mass, momi=total_momi, offsets=offsets, pos=pos, angle=angle, color = color, isResting = isResting, **kwargs)