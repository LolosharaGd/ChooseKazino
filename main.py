from Morztools.tools import * # type: ignore
import pygame as pg
from random import randint as rand
import math
import colorsys

pg.init()


def hsv2rgb(h,s,v):
    return v3([round(i * 255) for i in colorsys.hsv_to_rgb(h,s,v)])


def move_towards(n, target, maxdelta):
    if abs(n - target) <= maxdelta: return target
    if n < target: return n + maxdelta
    return n - maxdelta


class Particle:
    def __init__(self, pos, velocity, radius, gravity) -> None:
        self.pos = v2(pos)
        self.vel = v2(velocity)
        self.rad = float(radius)
        self.grav = v2(gravity)

    def step(self, delta):
        self.pos += self.vel * delta
        self.vel += self.grav * delta

    def accel(self, a_, delta):
        a = v2(a_)
        self.vel += a * delta


class Game:
    def __init__(self) -> None:
        self.res = v2(1000, 700)
        self.tick = 0
        self.fps = 50
        self.normalizedfps = 49
        self.clock = pg.time.Clock()
        self.dis = pg.display.set_mode(self.res.uw)
        self.pd = PygameDrawTool(self.dis)
        self.delta = 1/self.fps
        self.bigfont = pg.font.Font("ChooseKazino/JetBrainsMonoNL-Regular.ttf", 200)

        self.result = 2
        self.max = 4
        self.randoffs = rand(0, self.max - 1)

        self.num1 = v3(rand(0, self.max - 1), 0, 0)
        self.num2 = v3(rand(0, self.max - 1), 0, 0)
        self.num3 = v3(rand(0, self.max - 1), 0, 0)
        self.numspacing = 200

        self.particles = []
        self.parttimer = 0
        self.parttimermax = 1
        self.partmult = 3
        self.partinitvel = v2(-20, 160)
        self.partgrav = v2(-10, 40)
        self.drag = 0.995

        self.oldparts = []
        self.oldptimer = 0
        self.oldptimermax = 1
        self.oldpmult = 3

        self.fakefpstimer = 5
        self.fakefpstimermax = 5

        self.border_hue = 0
        self.bord_hue_momentum = 0

        self.run()

    def render_text(self, text, font, center_position, color, render_immediately=True):
        the_text = font.render(text, True, v3(color).uw)
        the_text_position = the_text.get_rect(center=v2(center_position).uw)

        if render_immediately:
            self.dis.blit(the_text, the_text_position)
        else:
            return [the_text, the_text_position]

    def run(self):
        while True:
            self.dis.fill((0, 0, 0))
            self.tick += 1
            mpos = v2(pg.mouse.get_pos())
            self.parttimer -= 1
            if self.parttimer <= 0:
                self.parttimer = self.parttimermax
                for i in range(self.partmult):
                    self.particles.append(Particle(
                        v2(rand(0, int(self.res.x) + 200), -10), self.partinitvel+v2(rand(-20,20),rand(-20,20)), rand(1, 2), self.partgrav+v2(rand(-20,-20),rand(-20,20))
                    ))
            self.oldptimer -= 1
            if self.oldptimer <= 0:
                self.oldptimer = self.oldptimermax
                for i in range(self.oldpmult):
                    self.oldparts.append(v3(rand(0, int(self.res.x) + 200), -10, rand(1, 2)))

            for e in pg.event.get():
                if e.type == pg.QUIT:
                    quit()

                if e.type == pg.MOUSEBUTTONDOWN:
                    if e.button == 1:
                        self.max = 4

                        self.bord_hue_momentum = 2

                        self.num1.z = 40 + rand(-1, 1)
                        self.num2.z = 35 + rand(-1, 1)
                        self.num3.z = 30 + rand(-1, 1)

                        if e.pos[0] <= self.res.x / 2:
                            if e.pos[1] <= self.res.y / 2:
                                self.result = (0 + self.randoffs) % self.max
                            else:
                                self.result = (1 + self.randoffs) % self.max
                        else:
                            if e.pos[1] <= self.res.y / 2:
                                self.result = (3 + self.randoffs) % self.max
                            else:
                                self.result = (2 + self.randoffs) % self.max

                        self.randoffs = rand(0, self.max - 1)

                        # Push particles            
                        for i, part in enumerate(self.particles):
                            cursorpull = v2()
                            curdist = (mpos - part.pos).len
                            curstrength = 200
                            curmod = 0.3
                            if curdist <= curstrength:
                                cursorpull = (part.pos - mpos).normalized * (curstrength - curdist) * curmod

                            part.accel(cursorpull, 1)
                    elif e.button == 3:
                        self.max = 5

                        self.bord_hue_momentum = 2

                        self.num1.z = 39 + rand(-2, 2)
                        self.num2.z = 34 + rand(-2, 2)
                        self.num3.z = 30 + rand(-2, 2)

                        if (v2(e.pos) - self.res/2).len <= 70:
                            self.result = (4 + self.randoffs) % self.max
                        else:
                            if e.pos[0] <= self.res.x / 2:
                                if e.pos[1] <= self.res.y / 2:
                                    self.result = (0 + self.randoffs) % self.max
                                else:
                                    self.result = (1 + self.randoffs) % self.max
                            else:
                                if e.pos[1] <= self.res.y / 2:
                                    self.result = (3 + self.randoffs) % self.max
                                else:
                                    self.result = (2 + self.randoffs) % self.max

                        self.randoffs = rand(0, self.max - 1)

                        # Pull particles            
                        for i, part in enumerate(self.particles):
                            cursorpull = v2()
                            curdist = (mpos - part.pos).len
                            curstrength = 200
                            curmod = -1
                            if curdist <= curstrength:
                                cursorpull = (part.pos - mpos).normalized * (curstrength - curdist) * curmod

                            part.accel(cursorpull, 1)

            torem = []
            for i, part in enumerate(self.particles):
                cursorpull = v2()
                curdist = (mpos - part.pos).len
                curstrength = 200
                curmod = 0.5
                if curdist <= curstrength:
                    cursorpull = (part.pos - mpos).normalized * (curstrength - curdist) * curmod

                part.accel(cursorpull, self.delta)
                
                part.step(self.delta)
                part.vel *= self.drag
                if part.pos.y >= self.res.y + part.rad or part.pos.x < -part.rad:
                    torem = [i] + torem
            for i in torem:
                self.particles.pop(i)

            torem = []
            for i in range(len(self.oldparts)):
                move = v3(-rand(10, 90) * self.delta, rand(100, 200) * self.delta, 0)
                move.x += math.sin(self.oldparts[i].y / self.res.y * 30 + self.tick/150 + self.oldparts[i].x / self.res.x * 10) / 2 * rand(0, 2)
                self.oldparts[i] += move
                if self.oldparts[i].y >= self.res.y + self.oldparts[i].z:
                    torem = [i] + torem
            for i in torem:
                self.oldparts.pop(i)

            for j in [self.num1, self.num2, self.num3]:
                j.y += j.z * self.delta

                if j.y >= 1:
                    j.y = -1
                    j.x = rand(0, self.max - 1)

                    # Check if final
                    sm = j.z * (j.z - 0.1) / 2
                    if sm <= 20:
                        j.x = self.result

                j.z -= 0.1
                j.z = max(j.z, 0)

            if self.num1.z == 0:
                self.num1.y *= 0.9
                #self.num1.y = move_towards(self.num1.y, 0, self.delta)
            if self.num2.z == 0:
                self.num2.y *= 0.9
                #self.num2.y = move_towards(self.num2.y, 0, self.delta)
            if self.num3.z == 0:
                self.num3.y *= 0.9
                #self.num3.y = move_towards(self.num3.y, 0, self.delta)

            # Render
            self.render()

            self.clock.tick(self.fps)
            self.delta = 1/self.fps if self.clock.get_fps() == 0 else 1/self.clock.get_fps()

            self.fakefpstimer -= 1
            if self.fakefpstimer <= 0:
                self.fakefpstimer = self.fakefpstimermax
                if rand(0, 10) < 10:
                    self.normalizedfps = self.fps - 1 - self.randoffs + rand(0, 9)/10
                else:
                    self.normalizedfps = self.clock.get_fps()

            pg.display.set_caption(f"KAZINO URAAA | FPS:{self.normalizedfps:.1f}")
            pg.display.flip()

    def render(self):
        # Render numbers
        rev = 1 if self.max == 4 else -1
        self.render_text(str(int(self.num1.x)), self.bigfont, self.res/2 - v2(self.numspacing, -self.num1.y*200 * rev), 255 * (1 - abs(self.num1.y)))
        self.render_text(str(int(self.num2.x)), self.bigfont, self.res/2 + v2(0, self.num2.y*200 * rev), 255 * (1 - abs(self.num2.y)))
        self.render_text(str(int(self.num3.x)), self.bigfont, self.res/2 + v2(self.numspacing, self.num3.y*200 * rev), 255 * (1 - abs(self.num3.y)))

        # Around numbers
        self.border_hue = (self.bord_hue_momentum * self.delta + self.border_hue) % 1
        self.bord_hue_momentum = max(0, self.bord_hue_momentum - 0.005)
        border_color = hsv2rgb(self.border_hue, 1, 0.05 + self.bord_hue_momentum / 20)
        nmarghor = 70

        self.pd.rect(border_color, v2(), v2(self.res.x/2-self.numspacing-nmarghor, self.res.y))
        self.pd.rect(border_color, v2(self.res.x/2+self.numspacing+nmarghor, 0), self.res)
        self.pd.rect(border_color, v2(self.res.x/2-nmarghor, 0), v2(self.res.x/2-self.numspacing+nmarghor, self.res.y), 2)
        self.pd.rect(border_color, v2(self.res.x/2-nmarghor+self.numspacing, 0), v2(self.res.x/2+nmarghor, self.res.y), 2)

        nmargvert = 100
        self.pd.rect(border_color, 0, v2(self.res.x, self.res.y/2-nmargvert))
        self.pd.rect(border_color, v2(0, self.res.y/2+nmargvert), self.res)

        # Borders
        self.pd.rect(255, 0, self.res, 0, 5)
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert) + v2(-self.numspacing, 0), v2(nmarghor, nmargvert) * 2, 0, 5)
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert), v2(nmarghor, nmargvert) * 2, 0, 5)
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert) + v2(self.numspacing, 0), v2(nmarghor, nmargvert) * 2, 0, 5)

        # Particles
        for part in self.particles:
            self.pd.circle(230, part.pos, part.rad)

        # Old particles
        for part in self.oldparts:
            self.pd.circle(230, v2(part), part.z)


if __name__=="__main__":
    game = Game()
    