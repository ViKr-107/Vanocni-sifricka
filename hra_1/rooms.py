import json
import pygame
from settings import HEIGHT,WIDTH
from entities import Entity, Enemy, Boss
from paths import resource_path

def parse_room(file_id: str | int):
    #! add monitor size based scaling
    name: str
    id: int
    #parse
    if(type(file_id) == str):
        name = file_id+".json"
        id = int(file_id.strip("room_"))
    elif(type(file_id) == int):
        name= "room_"+str(file_id)+".json"
        id = file_id
    else: return
    #create
    with open(resource_path("rooms/")+name,"r") as file:
        data = json.load(file)
        r = Room(data)
        rooms[id] = r

#vsechny veci v room, jedna se o sprite
class Object(pygame.sprite.Sprite):
    def __init__(self, sprite: pygame.Surface, pos: tuple[float,float], size: tuple[float,float]):
        super().__init__()
        self.image = sprite
        self.pos: tuple[float, float] = pos
        self.size: tuple[float,float] = size
        self.image = pygame.transform.scale(self.image, self.size)
        self.rect = self.image.get_rect(center=self.pos)

#teleport mezi rooms, jedna se o sprite
class Door(Object):
    def __init__(self, sprite: pygame.Surface, pos: tuple[float,float], size: tuple[float,float], destinations: list[int]):
        super().__init__(sprite, pos, size)
        self.destinations: list[int] = destinations

#definice room
class Room:
    def __init__(self,data):
        self.objects: list[Object] = [] #no doors
        self.doors: list[Door] = []
        self.walls: list[Object] = []
        self.entities: list[Entity] = [] #! no Enemies or bosses
        self.enemies: list[Enemy] = []
        self.text: str = ""

        for obj in data["shapes"]:
            self.objects.append(
                Object(pygame.image.load(resource_path("sprites/"+obj["sprite"])).convert_alpha(), tuple(obj["pos"]), tuple(obj["size"]))
                )
        for obj in data["doors"]:
            self.doors.append(
                Door(pygame.image.load(resource_path("sprites/"+obj["sprite"])).convert_alpha(), tuple(obj["pos"]), tuple(obj["size"]), obj["destinations"])
                )
        for ent in data["entities"]:
            self.parse_entity(ent)
        for wall in self.get_walls():
            self.walls.append(wall)
        self.text = data["text"]
    
    def get_walls(self) -> list[Object]:
        image = pygame.image.load(resource_path("sprites/wall.png")).convert_alpha()
        wall_left = Object(image, (0,HEIGHT/2), (20,HEIGHT))
        wall_right = Object(image, (WIDTH,HEIGHT/2), (20,HEIGHT))
        wall_top = Object(image, (WIDTH/2,0), (WIDTH,20))
        pygame.transform.rotate(wall_top.image,90)
        wall_bottom = Object(image, (WIDTH/2,HEIGHT), (WIDTH,20))
        pygame.transform.rotate(wall_bottom.image,90)
        
        return [wall_left,wall_right,wall_top,wall_bottom]

    def set_orig_pos(self):
        for ent in self.enemies:
            ent.set_position(ent.orig_pos)
        for ent in self.entities:
            ent.set_position(ent.orig_pos)

    def parse_entity(self, data):
        match data["type"]:
            case "Enemy":
                e = Enemy(data["id"],(data["pos"][0],data["pos"][1]))
                self.enemies.append(e)
            case "Boss":
                b = Boss(data['id'],(data["pos"][0],data["pos"][1]))
                self.enemies.append(b) #! adding Boss to enemy list
            case "Entity":
                e = Entity(data["id"],(data["pos"][0],data["pos"][1]))
                self.entities.append(e)
            case _: pass


#container rooms
rooms: dict[int,Room]= dict()