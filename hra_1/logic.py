import pygame
from math import sqrt

import settings
from rooms import rooms, parse_room, Room, Door
from entities import Player, Player_sprite, Entity, Enemy, Boss
from projectiles import Projectiles, Shot
from menu import Gui_menu

floor: float = 5*settings.HEIGHT/6

class Logic:
    room: Room
    room_obstructions: pygame.sprite.Group = pygame.sprite.Group()
    room_doors: pygame.sprite.Group = pygame.sprite.Group()
    entities_render_group: pygame.sprite.Group = pygame.sprite.Group()
    player_render : pygame.sprite.GroupSingle = pygame.sprite.GroupSingle()

    def __init__(self, clock: pygame.time.Clock, screen: pygame.Surface, ):
        self.projectiles = Projectiles()
        self.clock = clock
        self.screen = screen
        self.gui = Gui_menu()
        self.player = Player()
        self.player_render.add(self.player.player_sprite)
        self.load_room(1)
        self.ticks: int = 0

    def rect_collision_move(self, mover: pygame.rect.Rect, walls: list[pygame.rect.Rect], dx: float, dy:float):
        move_away = [0,0]
        adj_dir: tuple[int,int]|list[int] = [0,0]
        for wall in walls:
            depths = [
                (wall.bottom - mover.top,(0,1)),
                (mover.bottom-wall.top,(0,-1)),
                (wall.right - mover.left,(1,0)),
                (mover.right-wall.left,(-1,0))
            ]
            depth, adj_dir = min(depths, key=lambda item: item[0])  
            #find the biggest needed correction
            if abs(depth*adj_dir[0])> abs(move_away[0]):
                move_away[0] = depth*adj_dir[0]
            if abs(depth*adj_dir[1])>abs(move_away[1]):
                move_away[1] = depth*adj_dir[1]
            #if correction would be needed in both directions, you need to get back
            if(move_away[0]*adj_dir[0]<0 or move_away[1]*adj_dir[1]<0):
                return (-dx,-dy)

        if(len(walls) == 1):
            wall = walls[0]
            depths_2 = { #* counting with tang, vector
                #* format: A = mover front, B = mover back, C = wall back (in direction of movement)
                #* → [AB,AC,CD,DB]
                (1,0):[mover.width , wall.right-mover.right , wall.width , mover.left-wall.left], #! positive value, for fitting inside 
                (-1,0):[mover.width , mover.left-wall.left , wall.width , wall.right-mover.right], 
                (0,1):[mover.height , wall.bottom-mover.bottom , wall.height, -wall.top+mover.top],  
                (0,-1):[mover.height , -wall.top+mover.top , wall.height , wall.bottom-mover.bottom],
            }

            #dostanu prave jeden nenulovy koeficient smerujici stejnym smerem jako smer, s nimz se pujde rovnobezne se zdi
            tx, ty = -adj_dir[1], adj_dir[0]
            if ((tx<0 and dx>0) or (tx>0 and dx<0)): tx = -tx
            if ((ty<0 and dy>0) or (ty>0 and dy<0)): ty = -ty
            overlaps = depths_2[(tx,ty)]

            touch = 0
            o1,o3 = overlaps[1], overlaps[3]
            if(o1>=0 and o3>=0): touch = overlaps[0]
            elif(o1<=0 and o3>=0): touch = overlaps[2]-overlaps[3]
            elif(o1>=0 and o3<=0): touch = overlaps[2]-overlaps[1]
            else: touch = overlaps[2]

            coef = (settings.SLIDE_FACT*touch+(overlaps[0]-touch))/overlaps[0]
            
            cx = coef if move_away[0] == 0 else 1
            cy = coef if move_away[1] == 0 else 1
            if(move_away == [0,0]):
                return (0,0)
            temp_vec = ( #*from origin to pushout pos
                (dx+move_away[0])*cx,
                (dy+move_away[1])*cy
            )
            return (
                temp_vec[0]-dx,
                temp_vec[1]-dy,
            )
        
        return (move_away[0],move_away[1])

    def goto_room(self,door: Door):
        self.reset_room()
        self.player.cords = [settings.WIDTH/2,settings.HEIGHT/2]
        self.load_room(door.destinations[self.ticks%len(door.destinations)])

    def load_room(self,id: int):
        if(rooms.get(id) == None):
            parse_room(id)
        self.room = rooms[id]
        for door in self.room.doors:
            self.room_doors.add(door)
        for obj in self.room.objects:
            self.room_obstructions.add(obj)
        for ent in self.room.entities:
            self.entities_render_group.add(ent)
        for ent in self.room.enemies:
            self.entities_render_group.add(ent)    
        for wall in self.room.walls:
            self.room_obstructions.add(wall)
        #* change room desc
        if(id==14): self.room.text = "Kod je jezisek" #* aby se to spatne dohledavalo
        self.gui.set_text(self.room.text, "room", (self.gui.hp.right + 10, settings.HEIGHT+ settings.GUI_H/2))

    def reset_room(self):
        self.room.set_orig_pos()
        self.projectiles.resetShots()
        self.room_obstructions.empty()
        self.room_doors.empty()
        self.entities_render_group.empty()

    def restart(self):
        self.reset_room()
        self.load_room(1)
        #self.projectiles.resetShots()
        self.player.resetPlayer()

    def collision_manage(self, shift: tuple[float,float]):
        doors_entered = pygame.sprite.spritecollide(self.player_render.sprite,self.room_doors,False)
        obstruction_collissions = pygame.sprite.spritecollide(self.player_render.sprite,self.room_obstructions,False)
        monster_obstruction_collisions = pygame.sprite.groupcollide(self.entities_render_group,self.room_obstructions,False,False)

        #*obstruction collisions
        if(len(obstruction_collissions)>0):
            obstructions = [obs.rect for obs in obstruction_collissions]
            self.player.move_player(
                self.rect_collision_move(self.player.player_sprite.rect, obstructions, shift[0], shift[1])
                ,True)
            doors_entered.clear()

        for entity in monster_obstruction_collisions:
            if len(monster_obstruction_collisions[entity])>0:
                obstructions = [obs.rect for obs in monster_obstruction_collisions[entity]]
                entity.move(
                    self.rect_collision_move(entity.rect, obstructions, entity.last_step[0], entity.last_step[1])
                    ,True)

        #*player x enemy collision:
        enemy_collisions = pygame.sprite.groupcollide(self.player_render,self.entities_render_group,False,False)
        collided_enemies = enemy_collisions.get(self.player.player_sprite)
        if collided_enemies != None:
            for enemy in collided_enemies:
                self.player.take_damage(enemy.body_damage,self.ticks, gui = self.gui)

        #* doors entered
        if(len(self.entities_render_group) == 0):
            if(len(doors_entered)>0):
                self.player.take_damage(-20, self.ticks, True, self.gui)
                self.goto_room(doors_entered[0])

        #* shots recieved
        shot_wall_col_e = pygame.sprite.groupcollide(self.projectiles.enemy_sprites,self.room_obstructions,True,False)
        shot_wall_col_p = pygame.sprite.groupcollide(self.projectiles.player_sprites,self.room_obstructions,True,False)
        shot_player_col : dict[Player_sprite, list[Shot]]= pygame.sprite.groupcollide(self.player_render,self.projectiles.enemy_sprites,False,True)
        shot_enemy_col = pygame.sprite.groupcollide(self.entities_render_group,self.projectiles.player_sprites,False, True)
        hits = shot_player_col.get(self.player.player_sprite)
        if(hits != None):
            for s in hits:
                self.player.take_damage(s.damage,self.ticks,gui = self.gui)
        for enemy in self.entities_render_group:
            hits = shot_enemy_col.get(enemy)
            if(hits != None):
                for s in hits:
                    enemy.hp -= s.damage
                    if(enemy.hp<=0): self.entities_render_group.remove(enemy)

    # real ones ↓

    def draw(self):
        self.room_doors.draw(self.screen)
        self.room_obstructions.draw(self.screen)
        self.entities_render_group.draw(self.screen)
        self.player_render.draw(self.screen)
        self.projectiles.draw_projectiles(self.screen)
        self.gui.draw(self.screen) #* has to be drawn last

    def evaluate(self, keys: pygame.key.ScancodeWrapper):
        self.projectiles.releaseFromQueue(self.ticks)
        direction: tuple[float,float] = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT], keys[pygame.K_DOWN] - keys[pygame.K_UP])
        shift = self.player.move_player(direction) #* does the movement, but additionally stores information about it
        self.projectiles.moveShots()       

        #* enemies behaviour
        for entity in self.entities_render_group:
            if entity.__class__ == Enemy or entity.__class__ == Boss:
                entity.evaluate_behaviour(self.player.cords,self.ticks,self.projectiles)

        self.collision_manage(shift)

        if self.player.hp<=0: return False
        return True

    def evaluate_event(self,event:pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.projectiles.queue_add(self.player.attack(self.ticks))
