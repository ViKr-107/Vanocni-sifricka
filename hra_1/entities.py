import json
import random
import settings
import pygame
from math import sqrt
from projectiles import Projectiles, Attack, shot_template
from math_utils import normalize, offset_vec
from menu import Gui_menu

from paths import resource_path

floor: float = 5*settings.HEIGHT/6
        
class Player_sprite(pygame.sprite.Sprite):
    def __init__(self, cord: tuple[float,float]):
        super().__init__()
        self.image = pygame.image.load(resource_path("sprites/player.png")).convert_alpha()
        self.image = pygame.transform.scale(self.image, (min(settings.WIDTH,settings.HEIGHT)/10,min(settings.WIDTH,settings.HEIGHT)/10))
        self.rect = self.image.get_rect(center = cord)

    def update_pos(self, cord: tuple[float,float]):
        self.rect.center = (round(cord[0]), round(cord[1]))

#nejde o sprite
class Player:
    def __init__(self):
        self.cords = [settings.WIDTH/2,floor]
        self.speed = 3
        self.hp = 100
        self.last_time_damaged: int =0
        self.inv_frames: int = 20
        self.last_shot_time: int = 0
        #prepare sprite
        self.player_sprite = Player_sprite(self.cords)
        self.attacks: dict[str, Attack] = {"basic": Attack([(
            5, self.speed, 0, 5, 0)], 40,True
            )}

    def move_player(self, dir: tuple[float,float], absolute: bool = False):
        if not absolute:
            koef: float = 0 if (dir[0]==0 and dir[1]==0) else 1/sqrt(dir[0]**2 + dir[1]**2)
            self.cords[0] += dir[0]*koef*self.speed
            self.cords[1] += dir[1]*koef*self.speed
            self.player_sprite.update_pos(self.cords)
            return (dir[0]*koef*self.speed,dir[1]*koef*self.speed)
        else:
            self.cords[0] += dir[0]
            self.cords[1] += dir[1]
            self.player_sprite.update_pos(self.cords)
            return None

    def take_damage(self, damage:int, time: int, strict: bool=False, gui: Gui_menu|None = None ):
        if(not strict):
            if(time>self.last_time_damaged+self.inv_frames):
                self.last_time_damaged = time
                self.hp -= damage
        else:
            self.last_time_damaged = time
            self.hp -= damage

        if gui!= None:
            gui.change_hp(self.hp)

    def set_player_position(self, dir: tuple[float,float]):
        self.cords[0] = dir[0]
        self.cords[1] = dir[1]
        self.player_sprite.update_pos(self.cords)

    def resetPlayer(self, pos: tuple[float, float] = (settings.WIDTH/2,floor)):
        self.hp = 100
        self.set_player_position(pos)

    def attack(self, time: int ,name: str = "basic"):
        aim = pygame.mouse.get_pos()
        dir: tuple[float,float] = (aim[0]-self.cords[0],aim[1]-self.cords[1])
        attack: Attack|None = self.attacks.get(name)
        if(attack != None):
            if(time>attack.cooldown+self.last_shot_time):
                self.last_shot_time = time
                return attack.shoot(time,dir,self.cords)
            else: return None
        else: return None

class Entity(pygame.sprite.Sprite):
    datas = None

    def __init__(self, id: int, pos: tuple[float,float]):
        super().__init__()
        self.last_step: tuple[float,float] = (0,0)
        self.orig_pos = pos
        
        #* given data
        self.pos: list[float] = [pos[0],pos[1]]
        
        #* from entity type
        data = self.parse_entity_data(self.datas, id, self.__class__.__name__)
        self.image: pygame.surface.Surface = pygame.image.load(resource_path(data["image"])).convert_alpha()
        self.image = pygame.transform.scale(self.image, (min(settings.WIDTH,settings.HEIGHT)/10,min(settings.WIDTH,settings.HEIGHT)/10))
        #!apply scaling relative to window size
        self.rect: pygame.rect.Rect = self.image.get_rect(center = (self.pos[0],self.pos[1]))

    def parse_entity_data(self, datas, id:int, type:str):
        #! add monitor size based scaling
        if(datas == None):
            with open(resource_path("entities.json"),"r") as file:
                datas = json.load(file)
        data = datas[str(id)]
        if(not type in data["types"]):
            return datas[type] #* musi existovat zachytna default instance
        else: return datas[str(id)]

    def move(self, vec: tuple[float,float], modifier: float = 1, absolute = False):
        if not absolute:
            vec = normalize(vec)
            mov = (vec[0]*modifier,vec[1]*modifier)
            self.pos[0] += mov[0]
            self.pos[1] += mov[1]
            self.update_position()
            self.last_step=mov
        else:
            self.pos[0] += vec[0]
            self.pos[1] += vec[1]
            self.update_position()

    def set_position(self,pos: tuple[float,float]):
        self.pos[0] = pos[0]
        self.pos[1] = pos[1]
        self.update_position(pos)

    def update_position(self,vec: tuple[float,float]|None = None):
        if vec==None:
            self.rect.center = (round(self.pos[0]), round(self.pos[1]))
        else:
            self.rect.center = (round(vec[0]), round(vec[1]))

class Enemy(Entity): #! all child classes have to have attack
    def __init__(self, id: int, pos: tuple[float,float]):
        pygame.sprite.Sprite.__init__(self)
        #* not pre defined data
        self.last_shot_time = 0
        self.last_move: int = 0
        self.moving_time: int = settings.FPS*3
        self.behaviour: str = "Waiting"
        self.behaviours: list[str] = ["Waiting", "Melee", "Shoot"]
        self.go_dir: list[float] = [0,0]
        self.last_step: tuple[float,float] = (0,0)
        
        #* given data
        self.pos: list[float] = [pos[0],pos[1]]
        self.orig_pos = pos
        
        #* from entity type
        data = self.parse_entity_data(self.datas, id, self.__class__.__name__)
        self.image: pygame.surface.Surface = pygame.image.load(resource_path("sprites/"+data["image"])).convert_alpha()
        self.image = pygame.transform.scale(self.image, (min(settings.WIDTH,settings.HEIGHT)/10,min(settings.WIDTH,settings.HEIGHT)/10))
        #!apply scaling relative to window size
        self.rect: pygame.rect.Rect = self.image.get_rect(center = (self.pos[0],self.pos[1]))
        self.hp: int = data["hp"]
        self.attacks: list[Attack]|None = self.parse_attacks(data["attacks"])
        self.body_damage = data["body"]
        self.speed = data["speed"]

    def set_behaviour(self, ticks: int):
        self.behaviour = self.behaviours[ticks%len(self.behaviours)]
        if(self.speed == 0 and self.behaviour=="Melee"): self.behaviour = "Shoot"

    def evaluate_behaviour(self, p_pos:tuple[float,float], ticks: int, projectiles: Projectiles):
        if(ticks>self.last_move+self.moving_time):
            self.set_behaviour(ticks)
            self.last_move = ticks
            match self.behaviour:
                case "Waiting":
                    self.moving_time = 10
                case "Melee":
                    self.moving_time = settings.FPS*3
                    dir = normalize((p_pos[0]-self.pos[0],p_pos[1]-self.pos[1]))
                    self.go_dir[0] = dir[0]
                    self.go_dir[1] = dir[1]
                case "Shoot":
                    dir = offset_vec(
                        normalize((self.pos[0]-p_pos[0],self.pos[1]-p_pos[1]))
                        , 90, ticks
                    )
                    self.go_dir[0] = dir[0]
                    self.go_dir[1] = dir[1]
                    self.moving_time = settings.FPS*2
        
        match self.behaviour:
            case "Waiting":
                pass
            case "Melee":
                self.move((self.go_dir[0],self.go_dir[1]))    
            case "Shoot":
                self.move((self.go_dir[0],self.go_dir[1]))
                projectiles.queue_add(self.attack(ticks,p_pos))

    def move(self, vec: tuple[float,float], modifier: float = 1, absolute = False):
        if not absolute:
            vec = normalize(vec)
            mov = (vec[0]*self.speed*modifier,vec[1]*self.speed*modifier)
            self.pos[0] += mov[0]
            self.pos[1] += mov[1]
            self.update_position()
            self.last_step=mov
        else:
            self.pos[0] += vec[0]
            self.pos[1] += vec[1]
            self.update_position()

    def attack(self, time: int, aim: tuple[float,float]):
        if(self.attacks==None): return None
        dir: tuple[float,float] = (aim[0]-self.pos[0],aim[1]-self.pos[1])
        attack: Attack|None = self.attacks[time%len(self.attacks)]
        if(attack != None):
            if(time>attack.cooldown+self.last_shot_time):
                self.last_shot_time = time
                return attack.shoot(time,dir,(self.pos[0],self.pos[1]))
            else: return None
        else: return None

    def parse_attacks(self, data):
        attacks: list[Attack] = []
        if len(data)==0: return None

        for attack in data:
            cooldown = attack[1]
            attack = attack[0]
            #*this data version of attack (shot) is:
            #* list: (shot_template, number of repetitions, change of angle)
            template: list[shot_template] = []
            for shot in attack:
                for i in range(0,shot[1]):
                    if(shot[1]!=0):
                        if(shot[1]%2==0):
                            spread = ((-1)^i) * (1+i//2) * shot[2]
                        else:
                            spread = 0 if i==0 else ((-1)**i) * ((1+i)//2) * shot[2]
                    template.append((shot[0][0],shot[0][1],spread,shot[0][3],shot[0][4]+2*i))
            attacks.append(Attack(template, cooldown))
        
        return attacks

class Boss(Enemy):
    def __init__(self, id: int, pos: tuple[float,float]):
        pygame.sprite.Sprite.__init__(self)
        #* not pre defined data
        self.last_shot_time = 0
        self.last_move: int = 0
        self.moving_time: int = settings.FPS*3
        self.behaviour: str = "Waiting"
        self.behaviours: list[str] = ["Waiting", "Melee", "Shoot"]
        self.go_dir: list[float] = [0,0]
        
        #* given data
        self.pos: list[float] = [pos[0],pos[1]]
        self.orig_pos = pos
        
        #* from entity type
        data = self.parse_entity_data(self.datas, id, self.__class__.__name__)
        self.image: pygame.surface.Surface = pygame.image.load(resource_path("sprites/"+data["image"])).convert_alpha()
        self.image = pygame.transform.scale(self.image, (min(settings.WIDTH,settings.HEIGHT)/10,min(settings.WIDTH,settings.HEIGHT)/10))
        #!apply scaling relative to window size
        self.rect: pygame.rect.Rect = self.image.get_rect(center = (self.pos[0],self.pos[1]))
        self.hp: int = data["hp"]
        self.attacks: list[Attack]|None = self.parse_attacks(data["attacks"])
        self.body_damage = data["body"]
        self.speed = data["speed"]

        
