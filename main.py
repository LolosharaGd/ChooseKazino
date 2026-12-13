from Morztools.tools import * # type: ignore
import pygame as pg
from random import randint as rand
import math
import colorsys

pg.init()

alph = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
codes = ["0","1","2","3","4","5","6","7","8","9","A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
codesorig = ["0","1","2","3","4","5","6","7","8","9","A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]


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


class SoundEffect:
    def __init__(self, files, volume, volume_mult = 1) -> None:
        self.sfx = []
        for filename in files:
            self.sfx.append([
                pg.mixer.Sound(filename),
                pg.mixer.Sound(filename),
                0
            ])

        self.volume_mult = volume_mult
        self.set_volume(volume * self.volume_mult)

    def play_random(self):
        randind = rand(0, len(self.sfx) - 1)
        self.sfx[randind][self.sfx[randind][2]].play()
        self.sfx[randind][2] = 1 - self.sfx[randind][2]

    def set_volume(self, value):
        for sfxset in self.sfx:
            sfxset[0].set_volume(value * self.volume_mult)
            sfxset[1].set_volume(value * self.volume_mult)


class Game:
    def __init__(self) -> None:
        self.res = v2(1000, 700)
        self.tick = 0
        self.fps = 100
        self.clock = pg.time.Clock()
        self.dis = pg.display.set_mode(self.res.uw)
        self.alphadis = pg.Surface(self.res.uw).convert_alpha()
        self.alpha = 80
        self.alphadis.set_alpha(self.alpha)
        self.pd = PygameDrawTool(self.dis)
        self.delta = 1/self.fps
        self.bigfont = pg.font.Font("JetBrainsMonoNL-Regular.ttf", 200)
        self.mediumfont = pg.font.Font("JetBrainsMonoNL-Regular.ttf", 130)
        self.medsmalfont = pg.font.Font("JetBrainsMonoNL-Regular.ttf", 50)
        self.smallfont = pg.font.Font("JetBrainsMonoNL-Regular.ttf", 20)

        self.result = 2
        self.prevresult = self.result
        self.max = 4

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
        self.borderwidth = 5
        self.maxslidersize = 20

        self.mpress = v3()

        self.inputing = False
        self.inputtarget = 0
        self.runninginput = ""

        self.codeshowprogress = 0
        self.target_csp = 0

        self.sfx_volume = 0.1
        self.sfx_tick = SoundEffect([r"Sounds\tick.wav", r"Sounds\tick2.wav", r"Sounds\tick3.wav", r"Sounds\tick4.wav", r"Sounds\tick5.wav"], self.sfx_volume)
        self.sfx_bighit = SoundEffect([r"Sounds\bighit.wav", r"Sounds\parry-ultrakill.mp3", r"Sounds\Explosion2.wav"], self.sfx_volume, 2)
        self.sfx_jingle = SoundEffect([r"Sounds\jingle.wav"], self.sfx_volume, 1)
        self.jingled = False

        self.snow_visual = 0
        self.snow_buildup = 0
        self.snowing_speed = 0.0001
        self.snow_washoff = v3(0.005, 0.03, 0.14)  # Small, medium, big

        self.run()

    def render_text(self, text, font, center_position, color, render_immediately=True, align="c"):
        the_text = font.render(text, True, v3(color).uw)
        the_text_position = the_text.get_rect(center=v2(center_position).uw)
        if align == "l":
            the_text_position = the_text.get_rect(midleft=v2(center_position).uw)

        if render_immediately:
            self.dis.blit(the_text, the_text_position)
        else:
            return [the_text, the_text_position]

    def run(self):
        while True:
            self.dis.blit(self.alphadis, (0, 0))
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
                        self.mpress.x = 1

                        # Check if pressed number indicator
                        for i in range(self.max):
                            mnindpos = v2(self.borderwidth*2) + v2(self.maxslidersize + self.borderwidth, 0)*i
                            # If hovering over max number indicator
                            if mnindpos.x < mpos.x < mnindpos.x + self.maxslidersize and mnindpos.y < mpos.y < mnindpos.y + self.maxslidersize:
                                if self.inputing:
                                    codes[self.inputtarget] = self.runninginput
                                    self.inputing = False
                                else:
                                    self.inputing = True
                                    self.inputtarget = i
                                    self.runninginput = codes[i]
                                break

                        self.push_particles(mpos, 200, 0.5)
                    elif e.button == 2:
                        self.mpress.y = 1
                    elif e.button == 3:
                        self.mpress.z = 1

                        # Check if pressed number indicator
                        for i in range(self.max):
                            mnindpos = v2(self.borderwidth*2) + v2(self.maxslidersize + self.borderwidth, 0)*i
                            # If hovering over max number indicator
                            if mnindpos.x < mpos.x < mnindpos.x + self.maxslidersize and mnindpos.y < mpos.y < mnindpos.y + self.maxslidersize:
                                if self.inputing:
                                    codes[self.inputtarget] = self.runninginput
                                    self.inputing = False
                                codes[i] = codesorig[i]
                                break

                        self.push_particles(mpos, 200, -0.5)

                elif e.type == pg.MOUSEBUTTONUP:
                    if e.button == 1:
                        self.mpress.x = 0
                    elif e.button == 2:
                        self.mpress.y = 0
                    elif e.button == 3:
                        self.mpress.z = 0

                elif e.type == pg.KEYDOWN:
                    if self.inputing:
                        if e.unicode == "\x08" and len(self.runninginput) > 0:
                            self.runninginput = self.runninginput[:-1]
                        elif e.unicode == "\x1b" or e.unicode == "\r":
                            self.inputing = False
                            codes[self.inputtarget] = self.runninginput
                        else:
                            self.runninginput += e.unicode
                    else:
                        self.prevresult = self.result
                        self.result = rand(0, self.max - 1)

                        if e.unicode == " ":
                            self.bord_hue_momentum = 1
                            
                            self.num1.z = 14
                            self.num2.z = 12
                            self.num3.z = 10

                            self.snow_buildup -= self.snow_washoff.x
                        elif e.unicode == "q":
                            self.bord_hue_momentum = 4.4
                            
                            self.num1.z = 80 + rand(-2, 2)
                            self.num2.z = 75 + rand(-2, 2)
                            self.num3.z = 70 + rand(-2, 2)

                            self.sfx_bighit.play_random()
                            self.push_particles(self.res/2 - v2(self.numspacing, 0), 250, 2)
                            self.push_particles(self.res/2, 250, 2)
                            self.push_particles(self.res/2 + v2(self.numspacing, 0), 250, 2)

                            self.snow_buildup -= self.snow_washoff.z
                        else:
                            self.bord_hue_momentum = 2
                            
                            self.num1.z = 40 + rand(-10, 10)/10
                            self.num2.z = 38 + rand(-10, 10)/10
                            self.num3.z = 36 + rand(-10, 10)/10

                            self.snow_buildup -= self.snow_washoff.y

            # Configure maximum
            if self.mpress.y:
                if self.num1.z == 0 and self.num2.z == 0 and self.num3.z == 0:
                    self.max = min(max(1, int((mpos.x - self.borderwidth*2)//(self.maxslidersize+self.borderwidth) + 1)), len(alph) + 10)
                else:
                    self.num1.z = 0
                    self.num2.z = 0
                    self.num3.z = 0
                    self.bord_hue_momentum = 0

            # Configure volume
            if self.mpress.x and mpos.y >= self.res.y-self.borderwidth*2-self.maxslidersize:
                self.sfx_volume = max(0, min(1, (mpos.x - self.borderwidth*2) / (self.res.x - self.borderwidth*4)))
                self.sfx_tick.set_volume(self.sfx_volume)
                self.sfx_bighit.set_volume(self.sfx_volume)

            particle_hits = 0
            snow_height = self.res.y - self.borderwidth - ((self.res.y - self.borderwidth*2) * self.snow_visual)
            # Particles
            torem = []
            for i, part in enumerate(self.particles):
                part.step(self.delta)
                part.vel *= self.drag
                if part.pos.y >= snow_height + part.rad:
                    torem = [i] + torem
                    particle_hits += 1
            for i in torem:
                self.particles.pop(i)

            torem = []
            for i in range(len(self.oldparts)):
                move = v3(-rand(10, 90) * self.delta, rand(100, 200) * self.delta, 0)
                move.x += math.sin(self.oldparts[i].y / self.res.y * 30 + self.tick/150 + self.oldparts[i].x / self.res.x * 10) / 2 * rand(0, 2)
                self.oldparts[i] += move
                if self.oldparts[i].y >= snow_height + self.oldparts[i].z:
                    torem = [i] + torem
                    particle_hits += 1
            for i in torem:
                self.oldparts.pop(i)

            # Do snow
            if self.snow_buildup < 0: self.snow_buildup = 0
            if self.snow_buildup > 1: self.snow_buildup = 1
            self.snow_buildup += self.snowing_speed*self.delta*particle_hits/(min(0.5, self.snow_buildup)*19 + 1)
            self.snow_visual += (self.snow_buildup - self.snow_visual)*0.08

            # Scroll numbers
            for i, j in enumerate([self.num1, self.num2, self.num3]):
                j.y += j.z * self.delta

                # Number scrolled too far
                if j.y >= 1:
                    j.y = -1
                    j.x = rand(0, self.max - 1)
                    self.sfx_tick.play_random()

                    # Check if final
                    sm = (j.z * (j.z - 0.1)) / 2
                    # print(f"{i} {sm:.2f}")
                    if sm <= 15:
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
            
            if self.num1.z == self.num2.z == self.num3.z == 0 and\
               self.num1.x == self.num2.x == self.num3.x and\
               abs(self.num1.y) <= 0.02 and abs(self.num2.y) <= 0.02 and abs(self.num3.y) <= 0.02 and\
               codes[self.result] != codesorig[self.result]:
                self.target_csp = 1
            else:
                self.target_csp = 0
            self.codeshowprogress += (self.target_csp - self.codeshowprogress) * 0.15

            if self.num1.z == self.num2.z == self.num3.z == 0 and\
                self.num1.x == self.num2.x == self.num3.x == 6 and\
                abs(self.num1.y) <= 0.02 and abs(self.num2.y) <= 0.02 and abs(self.num3.y) <= 0.02 and\
                not self.jingled:
                self.jingled = True
                self.sfx_jingle.play_random()

            self.border_hue = (self.border_hue + 0.1*self.delta) % 1

            # Render
            self.render()

            self.clock.tick(self.fps)
            self.delta = 1/self.fps if self.clock.get_fps() == 0 else 1/self.clock.get_fps()

            pg.display.set_caption(f"KAZINO URAAA | FPS:{self.clock.get_fps():.1f}")
            pg.display.flip()

    def render(self):
        mpos = v2(pg.mouse.get_pos())
        nmarghor = 70
        nmargvert = 100
        # Render numbers
        numtotext = lambda x: str(int(x)) if x < 10 else alph[x - 10]
        progtobright = lambda x: 255 * min(1, max(0, 1 - abs(x * 0.7)))
        randtextoffs = lambda x: v2(rand(-15, 15), rand(-20, 20)) * (x / 100)
        self.render_text(
            numtotext(self.num1.x),
            self.bigfont,
            self.res/2 - v2(self.numspacing, -self.num1.y*200) + randtextoffs(self.num1.z),
            progtobright(self.num1.y)
            )
        self.render_text(
            numtotext(self.num2.x),
            self.bigfont,
            self.res/2 + v2(0, self.num2.y*200) + randtextoffs(self.num2.z),
            progtobright(self.num2.y)
            )
        self.render_text(
            numtotext(self.num3.x),
            self.bigfont,
            self.res/2 + v2(self.numspacing, self.num3.y*200) + randtextoffs(self.num3.z),
            progtobright(self.num3.y)
        )

        # Speed lines on numbers
        l_ = [self.num1, self.num2, self.num3]
        start = self.res/2 - v2(self.numspacing, 0)
        for i in range(3):
            center = start + v2(self.numspacing * i, 0)
            if l_[i].y == -1 and l_[i].z > 9:
                for j in range(8):
                    randoffs = v2(rand(0, nmarghor*2 + 1) - nmarghor, rand(0, nmargvert*2 + 1) - nmargvert)
                    self.pd.rect(180, center + randoffs, v2(rand(2,3), nmargvert+rand(-10,10)), 1)

        # Around numbers
        self.border_hue = (self.bord_hue_momentum * self.delta + self.border_hue) % 1
        self.bord_hue_momentum = max(0, self.bord_hue_momentum - 0.005)
        border_color = hsv2rgb(self.border_hue, 1, 0.05 + self.bord_hue_momentum / 9)

        self.pd.rect(border_color, v2(), v2(self.res.x/2-self.numspacing-nmarghor, self.res.y))
        self.pd.rect(border_color, v2(self.res.x/2+self.numspacing+nmarghor, 0), self.res)

        self.pd.rect(border_color, v2(self.res.x/2-nmarghor, 0), v2(self.res.x/2-self.numspacing+nmarghor, self.res.y), 2)
        self.pd.rect(border_color, v2(self.res.x/2-nmarghor+self.numspacing, 0), v2(self.res.x/2+nmarghor, self.res.y), 2)

        self.pd.rect(border_color, 0, v2(self.res.x, self.res.y/2-nmargvert))
        self.pd.rect(border_color, v2(0, self.res.y/2+nmargvert), self.res)

        # Rainbow effect
        rbeffect_length = int(self.bord_hue_momentum * 10)
        rbring_width = self.borderwidth
        for i in range(rbeffect_length):
            hueshift = (rbeffect_length - i)/-70
            rb_border_color = hsv2rgb((self.border_hue + hueshift) % 1, 1, 0.05 + self.bord_hue_momentum / 9)
            self.pd.rect(rb_border_color, rbring_width*i, self.res-rbring_width*i*2,0,rbring_width)

        # Borders
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert) + v2(-self.numspacing, 0), v2(nmarghor, nmargvert) * 2, 0, self.borderwidth)
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert), v2(nmarghor, nmargvert) * 2, 0, self.borderwidth)
        self.pd.rect(255, self.res/2 - v2(nmarghor, nmargvert) + v2(self.numspacing, 0), v2(nmarghor, nmargvert) * 2, 0, self.borderwidth)

        # Particles
        for part in self.particles:
            self.pd.circle(230, part.pos, part.rad)
            # self.pd.rect(230, part.pos, part.rad*3, 1)

        # Old particles
        for part in self.oldparts:
            self.pd.circle(230, v2(part), part.z)
            # self.pd.rect(230, v2(part), part.z*3, 1)

        # Snow buildup
        self.pd.rect(230, v2(self.borderwidth, self.res.y - self.borderwidth + 1), v2(self.res.x - self.borderwidth*2, -self.snow_visual * (self.res.y - self.borderwidth*2)))

        # Max number indicator
        for i in range(self.max):
            mnindpos = v2(self.borderwidth*2) + v2(self.maxslidersize + self.borderwidth, 0)*i
            self.pd.rect((255 if i % 2 == 1 else 230) if i <= 9 else 200, mnindpos, self.maxslidersize)

            # If hovering over max number indicator
            if mnindpos.x < mpos.x < mnindpos.x + self.maxslidersize and mnindpos.y < mpos.y < mnindpos.y + self.maxslidersize and not self.inputing:
                self.render_text(codesorig[i], self.smallfont, v2(self.borderwidth*2, self.borderwidth*2 + self.maxslidersize + 10), 255, True, "l")
                self.render_text(codes[i], self.smallfont, v2(self.borderwidth*2, self.borderwidth*2 + self.maxslidersize + 30), 255, True, "l")

        if self.inputing:
            self.render_text("Введите новый вариант", self.smallfont, v2(self.borderwidth*2, self.borderwidth*2 + self.maxslidersize + 10), 255, True, "l")
            self.render_text(self.runninginput + ("_" if (self.tick//20)%2==0 else ""), self.smallfont, v2(self.borderwidth*2, self.borderwidth*2 + self.maxslidersize + 30), 255, True, "l")

        # Volume slider
        if mpos.y >= self.res.y-self.borderwidth*2-self.maxslidersize:
            self.pd.rect(255, v2(self.borderwidth * 2, self.res.y - self.borderwidth * 2), v2((self.res.x - self.borderwidth * 4) * self.sfx_volume, -self.maxslidersize))

        # Show code
        if self.codeshowprogress >= 0.01:
            self.pd.rect(0, self.res/2, v2(self.res.x, (nmargvert + 3)*2*self.codeshowprogress), 1)
            self.pd.rect(255, self.res/2, v2(self.res.x, (nmargvert + 3)*2*self.codeshowprogress), 1, self.borderwidth)

            # If moving now
            if self.num1.z != 0:
                chosenfont = self.mediumfont if len(codes[self.prevresult]) < 13 else self.medsmalfont
                self.render_text(
                    codes[self.prevresult],
                    chosenfont,
                    self.res*v2(1.5,0.5) - v2(self.res.x * self.codeshowprogress, 0),
                    255
                )
            else:
                chosenfont = self.mediumfont if len(codes[self.result]) < 13 else self.medsmalfont
                self.render_text(
                    codes[self.result],
                    chosenfont,
                    self.res*v2(-0.5,0.5) + v2(self.res.x * self.codeshowprogress, 0),
                    255
                )
        
        self.pd.rect(255, 0, self.res, 0, self.borderwidth)

    def push_particles(self, center, radius, force):
        for part in self.particles:
            push = v2()
            dist = (v2(center) - part.pos).len
            if dist <= radius:
                push = (part.pos - v2(center)).normalized * (radius - dist) * force

            part.accel(push, 1)


game = Game()
    