import math
from pygame.math import Vector2

from physics_objects import Polygon

# Returns a new contact object of the correct type
# This function has been done for you.
def generate_contact(a, b):
    # Check if a's type comes later than b's alphabetically.
    # We will label our collision types in alphabetical order, 
    # so the lower one needs to go first.
    if b.contact_type < a.contact_type:
        a, b = b, a
    # This calls the class of the appropriate name based on the two contact types.
    return globals()[f"Contact_{a.contact_type}_{b.contact_type}"](a, b)
    
# Resolves a contact (by the default method) and returns True if it needed to be resolved
def resolve_contact(contact, restitution=0, friction = 1):
    # Fill in stuff here
    overlap = contact.overlap()
    # check for overlap
    if overlap > 0:
        # resolve overlap
        a = contact.a
        b = contact.b
        normal = contact.normal()
        #tangent = Vector2(-normal.y, normal.x)
        tangent = normal.rotate(90)
        minv = 1 / (1/a.mass + 1/b.mass)
        shift = overlap * minv*normal
        a.pos += shift/a.mass
        b.pos -= shift/b.mass

        # check for velocities coming toward one another
        sa = contact.point() - a.pos
        sb = contact.point() - b.pos
        a_vel = a.vel + (sa).rotate(90) * a.avel
        b_vel = b.vel + (sb).rotate(90) * b.avel
        relative_velocity = a_vel - b_vel
        vn = relative_velocity.dot(normal)
        vt = relative_velocity.dot(tangent)
        if vt < 0:
            vt *= -1
            tangent *= -1
        if vn < 0:
            # resolve velocity
            Jnd = 1 / ((1/a.mass + 1/b.mass) + sa.rotate(90).dot(normal)/a.momi + sb.rotate(90).dot(normal)/b.momi)
            Jn = -((1 + restitution) * vn) * Jnd
            Jt = -minv * vt
            if abs(Jt) > friction * Jn:
                Jt = -friction * Jn
            else:
                slide = abs(vt / vn) * overlap
                a.pos -= minv / a.mass * slide * tangent
                b.pos += minv / b.mass * slide * tangent
            J = Jn * normal + Jt * tangent
            if (J.x/a.mass)**2 + (J.y/a.mass)**2 > 3:
                a.isResting = False
                b.isResting = False
            a.impulse(J, contact.point())
            b.impulse(-J, contact.point())
        return True
    return False

# Generic contact class, to be overridden by specific scenarios
class Contact():
    def __init__(self, a, b):
        self.a = a
        self.b = b
        self.renew()

    def renew(self):  # virtual function
        pass
 
    def overlap(self):  # virtual function
        return 0

    def normal(self):  # virtual function
        return Vector2(0, 0)

    def point(self): # virtual function
        return Vector2(0, 0)


# Contact class for two circles
class Contact_circle_circle(Contact):
    def __init__(self, a, b):
        super().__init__(a, b)

    def overlap(self):
        r = self.a.pos - self.b.pos
        return self.a.radius + self.b.radius - r.magnitude() # Fill in the appropriate expression

    def normal(self):
        if (self.a.pos - self.b.pos) == (0,0):
            return Vector2(1,0)
        return (self.a.pos - self.b.pos).normalize() # Fill in the appropriate expression

# Contact class for a circle and a wall
class Contact_circle_wall(Contact):
    def __init__(self, a, b):
        super().__init__(a,b)
        self.circle = a
        self.wall = b

    def overlap(self):
        return self.circle.radius - (self.circle.pos - self.wall.point1).dot(self.wall.normal)

    def normal(self):
        return self.wall.normal

    def point(self):
        return self.circle.pos - self.circle.radius*self.normal()

class Contact_wall_wall(Contact):
    def __init__(self, a, b):
        super().__init__(a,b)

class Contact_circle_polygon(Contact):
    def __init__(self, a, b):
        self.circle = a
        self.polygon = b
        super().__init__(a, b)

    def renew(self):
        # identify which case is occuring and save the index of the vertex or normal involved

        #loop over all sides
        min_overlap = math.inf
        for i, (point, normal) in enumerate(zip(self.polygon.points, self.polygon.normals)):
            overlap = self.circle.radius - (self.circle.pos - point).dot(normal)
            if overlap < min_overlap:
                min_overlap = overlap
                self.index = i
        self.circle_overlaps_side = True

        # check to see if we are actually overlapping a vertex
        # make sure the circle is not inside the polygon
        r1 = self.polygon.points[self.index]
        r0 = self.polygon.points[self.index - 1]
        tangent = r1 - r0
        if tangent.dot(self.circle.pos - r1) > 0:
            self.circle_overlaps_side = False
            # self.index is already set to be the index of this point
        elif tangent.dot(self.circle.pos - r0) < 0:
            self.circle_overlaps_side = False
            self.index = self.index - 1 # set self.index to match the index of this point

    def overlap(self):
        if self.circle_overlaps_side:
            # compute the overlap between a circle and a wall
            return self.circle.radius - (self.circle.pos - self.polygon.points[self.index]).dot(self.polygon.normals[self.index])
        else:
            # compute the overlap between 2 circles, the 2nd is the point (radius = 0)
            r = self.circle.pos - self.polygon.points[self.index]
            return self.circle.radius - r.magnitude()

    def normal(self):
        if self.circle_overlaps_side:
            # compute the normal between a circle and a wall
            return self.polygon.normals[self.index]
        else:
            # compute the normal between 2 circles, the 2nd is the point (radius = 0)
            if (self.a.pos - self.b.pos) == (0,0):
                return Vector2(1,0)
            return (self.circle.pos - self.polygon.points[self.index]).normalize()

    def point(self):
        return self.circle.pos - self.circle.radius*self.normal()

class Contact_polygon_polygon(Contact):
    def __init__(self, a, b):
        self.a = a
        self.b = b
        super().__init__(a, b)

    def renew(self):
        # We need to keep track of the current minimum overlap
        min_overlap = math.inf
        max_overlap = -math.inf
        max_point = 0
        # As we calculate new overlaps, we compare with min_overlap, and adjust it as necessary.
        for i_side, (wall_point, wall_normal) in enumerate(zip(self.a.points, self.a.normals)):
            max_overlap = -math.inf
            # find the max overlap
            for j_point, point in enumerate(self.b.points):
                overlap = -(point - wall_point).dot(wall_normal)
                if overlap > max_overlap:
                    max_overlap = overlap                    
                    max_point = j_point
            # adjust min_overlap if max_overlap < min_overlap
            if max_overlap < min_overlap:
                min_overlap = max_overlap
                self.side_index = i_side
                self.point_index = max_point
                self.side_is_a = True
        # As we calculate new overlaps, we compare with min_overlap, and adjust it as necessary.
        for i_side, (wall_point, wall_normal) in enumerate(zip(self.b.points, self.b.normals)):
            max_overlap = -math.inf
            # find the max overlap
            for j_point, point in enumerate(self.a.points):
                overlap = -(point - wall_point).dot(wall_normal)
                if overlap > max_overlap:
                    max_overlap = overlap                    
                    max_point = j_point
            # adjust min_overlap if max_overlap < min_overlap
            if max_overlap < min_overlap:
                min_overlap = max_overlap
                self.side_index = i_side
                self.point_index = max_point
                self.side_is_a = False

    def overlap(self):
        if self.side_is_a:
            return -(self.b.points[self.point_index] - self.a.points[self.side_index]).dot(self.a.normals[self.side_index])
        else:
            return -(self.a.points[self.point_index] - self.b.points[self.side_index]).dot(self.b.normals[self.side_index])

    def normal(self):
        if self.side_is_a:
            return -self.a.normals[self.side_index]
        else:
            return self.b.normals[self.side_index]

    def point(self):
        if self.side_is_a:
            return self.b.points[self.point_index]
        else:
            return self.a.points[self.point_index]

class Contact_polygon_wall(Contact):
    def __init__(self, a, b):
        self.polygon = a
        self.wall = b
        self.index = 0
        super().__init__(a, b)

    def renew(self):
        # Find the point that has the most penetration with the wall.
        max_overlap = 0
        for i, point in enumerate(self.polygon.points):
            overlap = (point - self.wall.point1).dot(self.wall.normal)
            if overlap > max_overlap:
                max_overlap = overlap
                self.index = i # Save that index.

    def overlap(self):
        # Circle-Wall Overlap for the point as a circle radius = 0
        return (self.polygon.points[self.index] - self.wall.point1).dot(self.wall.normal)

    def normal(self):
        # Returns wall.normal
        return self.wall.normal

    def point(self):
        # Return the point
        return self.polygon.points[self.index]