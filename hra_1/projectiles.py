import pygame
import math_utils
from paths import resource_path

#* shot_template: damage, speed, spread, size, delay
shot_template = tuple[int,float,float,int,int]

class Shot(pygame.sprite.Sprite):
    def __init__(self, damage: int, speed: tuple[float,float], cord:tuple[float,float], size: int, players: bool = False): #Todo: add masks instead of rects, so that non square sprites can be used
        super().__init__()
        #sprite
        if(players): self.image = pygame.image.load(resource_path("sprites/white_sphere.png")).convert()
        else: self.image = pygame.image.load(resource_path("sprites/red_sphere.png")).convert()
        self.image = pygame.transform.scale(self.image,(size, size))

        #values
        self.damage = damage
        self.speed = speed
        self.pos: list[float] = [cord[0],cord[1]]
        self.players = players

        #image
        pygame.transform.scale(self.image, (size,size))
        self.rect = self.image.get_rect(center = cord)

    def move(self):
        self.pos[0] = self.pos[0] + self.speed[0]
        self.pos[1] = self.pos[1] + self.speed[1]
        self.update_pos((self.pos[0],self.pos[1]))

    def update_pos(self, cord: tuple[float,float]):
        self.rect.center = (round(cord[0]), round(cord[1]))

class Projectiles:
    def __init__(self):
        #self.player_projectiles: list[Shot] = []
        #self.enemy_projectiles: list[Shot] = []
        self.player_sprites: pygame.sprite.Group = pygame.sprite.Group()
        self.enemy_sprites: pygame.sprite.Group = pygame.sprite.Group()
        self.queue: list[tuple[Shot,int]] = []

    def newShot(self, damage: int, speed: tuple[float,float], cord:tuple[float,float], size: int = 5, players: bool = False):
        s = Shot(damage, speed, cord, size, players)
        if(players): 
            #self.player_projectiles.append(s)
            self.player_sprites.add(s)
        else: 
            #self.enemy_projectiles.append(s)
            self.enemy_sprites.add(s)
    
    def newShot_byClass(self, shot: Shot):
            if(shot.players): 
                #self.player_projectiles.append(s)
                self.player_sprites.add(shot)
            else: 
                #self.enemy_projectiles.append(s)
                self.enemy_sprites.add(shot)

    def queue_add(self, shots: list[tuple[Shot,int]]|None):
        if(shots != None):
            for s in shots:
                self.queue.append(s)
        else: pass

    def releaseFromQueue(self, time: int):
        stay: list[tuple[Shot,int]] = []
        if(len(self.queue)>0):
            for s in self.queue:
                if s[1]<=time:
                    self.newShot_byClass(s[0])
                else: 
                    stay.append(s)
            self.queue = stay
        else: pass

    def moveShots(self):
        for s in self.player_sprites:
            s.move()
        for s in self.enemy_sprites:
            s.move()

    def resetShots(self):
        self.player_sprites.empty()
        self.enemy_sprites.empty()
        #self.enemy_projectiles.clear()
        #self.player_projectiles.clear()

    def draw_projectiles(self, screen: pygame.surface.Surface):
        self.player_sprites.draw(screen)
        self.enemy_sprites.draw(screen)

class Attack:
    def __init__(self, list_shot_template:list[tuple[int,float,float,int,int]], cooldown: int ,players: bool = False):
        #* shot_template: damage, speed, spread, size, delay
        self.cooldown: int = cooldown
        self.players: bool = players
        self.shot_template = list_shot_template
        self.last_time_shot: int = 0

    def shoot(self, time: int, aim_dir: tuple[float,float], pos: tuple[float,float]): #* pos where to shoot from
        if(time>self.cooldown+self.last_time_shot):
            self.last_time_shot = time
            shots: list[tuple[Shot,int]] = [] #* the second int is delay
            for s in self.shot_template:
                pre_speed = math_utils.normalize(math_utils.rotate_vec(aim_dir,s[2]))
                shots.append((
                    Shot(
                        s[0],
                        (pre_speed[0]*s[1], pre_speed[1]*s[1]),
                        pos,
                        s[3],
                        self.players
                    ),s[4]+time)) #time of shot release
        else: shots = []
        return shots