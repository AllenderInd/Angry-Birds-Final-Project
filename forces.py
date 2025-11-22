import pygame
from pygame.math import Vector2
import itertools
import math

pygame.init()

class SingleForce:
    def __init__(self, objects_list =[] ):
        self.objects_list = objects_list

    def apply(self):
        for obj in self.objects_list:
            force = self.force(obj)
            obj.add_force(force)

    def force(self, obj):
        return Vector2(0,0)


class PairForce:
    def __init__(self, objects_list = []):
        self.objects_list = objects_list

    def apply(self):
        #loops that set a and b
        #either a double for loop (taking care to do each pair once)
        #o use itertools (specifically the function combination)
           for i in range( len ( self.objects_list ) - 1 ):
            for j in range( i + 1, len(  self.objects_list)):
                a = self.objects_list[i]
                b = self.objects_list[j]
                force = self.force(a, b)
                a.add_force( force )
                b.add_force( -force )

    def force(self, a, b): #virtual function
        return Vector2(0,0)


class BondForce:
    def __init__(self, pairs_list = []):
        self.pairs_list = pairs_list

    def apply(self):
        for a, b in self.pairs_list:
                force = self.force(a,b)
                a.add_force(force)
                b.add_force(-force)
 
    def force(self, a, b):
       return Vector2(0,0)


class Gravity(SingleForce):
    def __init__(self, acc = (0,0), **kwargs):
        self.acc = Vector2(acc)
        super().__init__(**kwargs)

    def force(self, obj):
        if obj.mass == math.inf:
            return Vector2(0,0)
        return obj.mass*self.acc

class Spring(BondForce):
    def __init__(self, stiffness, natural_length, damping, window, **kwargs):
        self.stiffness = stiffness
        self.natural_length = natural_length
        self.damping = damping
        self.window = window
        super().__init__(**kwargs)
    def force(self, a, b):
        r = a.pos - b.pos
        v = a.vel - b.vel 
        if (r == Vector2(0,0)):
            norm = Vector2(0.1,0.1)
        else:
            norm = r.normalize()
        #return ((-self.stiffness)*(r.magnitude() - self.natural_length) - (self.damping)*(Vector2.dot(v, r.normalize())))*r.normalize()
        return  (-self.stiffness * ((a.pos - b.pos).magnitude() - self.natural_length) - self.damping * Vector2.dot(a.vel - b.vel, norm)) * norm
    def draw(self):
        for a,b in self.pairs_list:
            pygame.draw.line(self.window, (0,0,0), a.pos, b.pos)


class AirDrag(SingleForce):
    def __init__(self, dragCoefficient = 0, airDensity = 0, windVel = (0,0), **kwargs):
        self.dragCoef = dragCoefficient
        self.fluidDensity = airDensity
        self.windVel = windVel
        super().__init__(**kwargs)
    def force(self, obj):
        v = obj.vel - self.windVel
        refArea = math.pi * (obj.radius / 1000)**2
        return ((-0.5) * (self.dragCoef) * (self.fluidDensity) * (refArea) * v.magnitude() * v)

class repel(PairForce):
    def __init__(self, k = 0, **kwargs):
        self.k = k
        super().__init__(**kwargs)
    def force(self, a, b):
        radA = a.radius
        radB = b.radius
        r = a.pos - b.pos
        mag = r.magnitude()
        if (r == Vector2(0,0)):
            norm = Vector2(0.1,0.1)
        else:
            norm = r.normalize()
        if radA + radB - mag > 0:
            return (self.k*(radA + radB - mag)*norm)
        else:
            return 0

class Friction(SingleForce):
    def __init__(self,mu = 0.3, gravity = 9.8, **kwargs):
        self.mu = mu
        self.gravity = gravity
        super().__init__(**kwargs)

    def force(self, obj):
        if obj.vel == Vector2(0,0):
            return Vector2(0,0)
        return -self.mu*self.gravity * obj.mass * obj.vel.normalize()


# Add Gravity, SpringForce, SpringRepulsion, AirDrag
