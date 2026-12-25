import pygame
import settings

class Menu:
    def __init__(self, screen: pygame.surface.Surface, font: pygame.font.Font):
        self.screen = screen
        #self.start = True
        tempx = settings.WIDTH
        tempy = settings.HEIGHT
        self.font = font
        text = self.font.render('Press play', True, pygame.color.Color(255,255,255),pygame.color.Color(0,200,150))
        button = text.get_rect(center = (tempx/2, tempy/2))
        self.texts: dict[str,tuple[pygame.surface.Surface,pygame.rect.Rect]] = {"start": (text,button)}


    def draw(self):
        for text in self.texts.items():
            self.screen.blit(text[1][0],text[1][1])

    def render_text(self,text:str, pos:tuple[float,float]):
        txt = self.font.render(text,True, pygame.color.Color(255,255,255),pygame.color.Color(0,200,150))
        btn = txt.get_rect(center = pos)
        return (txt,btn)

    def lost(self):
        self.texts.clear()
        tex = self.render_text("restart", (settings.WIDTH/2,settings.HEIGHT/2))
        self.texts["start"] = tex
        tex2 = self.render_text("you died", (settings.WIDTH/2,settings.HEIGHT/3))
        self.texts["big_message"] = tex2

class Gui_menu:
    def __init__(self):
        self.top = settings.HEIGHT
        self.font = pygame.font.Font('freesansbold.ttf', int(settings.GUI_H/2))

        #* values defines froms start
        text = self.font.render('HP: 100/100', True, pygame.color.Color(255,255,255),pygame.color.Color(0,0,0))
        button = text.get_rect(midleft = (settings.WIDTH/15, self.top + settings.GUI_H/2))

        self.texts: dict[str,tuple[pygame.surface.Surface,pygame.rect.Rect]] = {"hp":(text,button)}
        
        self.separator: pygame.rect.Rect = pygame.rect.Rect(
            0,self.top,settings.WIDTH,self.top/100
        )
        self.hp: pygame.rect.Rect = pygame.rect.Rect(
            button.right+10,self.top+10,100,self.top/100 -20
        )
        self.background: pygame.rect.Rect = pygame.rect.Rect(
            0,self.top,settings.WIDTH,settings.GUI_H
        )

    def draw(self, screen: pygame.surface.Surface):
        #background
        pygame.draw.rect(screen,pygame.color.Color(0,0,0),self.background)
        #separator
        pygame.draw.rect(screen,pygame.color.Color(255,0,0),self.separator)
        #hp
        pygame.draw.rect(screen,pygame.color.Color(255,0,0), self.hp)
        
        #extra messages
        for text in self.texts.items():
            screen.blit(text[1][0],text[1][1])

    def change_hp(self,hp:int):
        s = "HP: " + str(hp) + "/100"
        t = self.render_text(s, (settings.WIDTH/10, self.top + settings.GUI_H/2))
        self.texts["hp"] = t
        self.hp.width = hp
    
    def set_text(self,text:str, name: str, pos:tuple[float,float] = (0,0)):
        #* (0,0) should be used, if sure, there is instance in self.texts
        t = self.texts.get(name)
        if t!=None:
            pos = t[1].midleft

        tex = self.render_text(text,pos)
        self.texts[name] = tex

    def render_text(self,text:str, pos:tuple[float,float]):       
        txt = self.font.render(text,True, pygame.color.Color(255,255,255),pygame.color.Color(0,0,0))
        btn = txt.get_rect(midleft = pos)
        return (txt,btn)
    