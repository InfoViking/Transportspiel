import pygame
import sys
import os
import math

# -- Hilfsfunktion
def load_image_from_bilder(dateiname, breite, hoehe):
    basis = os.path.dirname(__file__)
    pfad = os.path.join(basis, "bilder", dateiname)
    try:
        img = pygame.image.load(pfad).convert_alpha()
        if breite is not None and hoehe is not None:
            img = pygame.transform.smoothscale(img, (breite, hoehe))
        return img
    except Exception as e:
        print(f"Bild konnte nicht geladen werden: {pfad} -> {e}")
        return None


def prüfe_spielende(screen, font):
    nachricht = None

    if lager.fuellstand >= 100:
        nachricht = ("Du hast gewonnen!", (0, 255, 0))
    elif fahrzeug.tankfuellstand <= 0:
        nachricht = ("Kein Treibstoff - Game Over!", (255, 0, 0))
    elif helikopter.ladung == 50:
        nachricht = ("Helikopter voll - Game Over!", (255, 0, 0))

    if nachricht:
        screen.fill(SCHWARZ)
        text = font.render(nachricht[0], True, nachricht[1])
        screen.blit(text, (BREITE // 2 - text.get_width() // 2, HOEHE // 2))
        pygame.display.flip()
        pygame.time.wait(3000)
        pygame.quit()
        sys.exit()

# -- Klassen --
# jedes Objekt was gezeichnet werden soll, hat Position und Größe
class PositionUndGroesse:
    def __init__(self, x, y, breite, hoehe, bilddatei=None):
        self.x = x
        self.y = y
        self.breite = breite
        self.hoehe = hoehe
        self.image = None
        if bilddatei:
            self.image = load_image_from_bilder(bilddatei, breite, hoehe)

    def rect(self):
        return pygame.Rect(self.x, self.y, self.breite, self.hoehe)

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(surface, (255, 0, 255), self.rect(), 1)

class Fahrzeug(PositionUndGroesse):
    def __init__(self, x, y, breite, hoehe, bilddatei=None, speed=7, tank=100):
        super().__init__(x, y, breite, hoehe, bilddatei)
        self.speed = speed
        self.tankfuellstand = tank
        self.ladung = 0

    def move(self, dx, dy, bounds):
        self.x += dx
        self.y += dy
        if self.x < 0: self.x = 0
        if self.y < 0: self.y = 0
        if self.x + self.breite > bounds[0]:
            self.x = bounds[0] - self.breite
        if self.y + self.hoehe > bounds[1]:
            self.y = bounds[1] - self.hoehe

        if dx != 0 or dy != 0:
            self.tankfuellstand -= 0.15
            if self.tankfuellstand < 0:
                self.tankfuellstand = 0

class Helikopter(PositionUndGroesse):
    def __init__(self, x, y, breite, hoehe, bilddatei=None, speed=8, tank=100):
        super().__init__(x, y, breite, hoehe, bilddatei)
        self.speed = speed
        self.tankfuellstand = tank
        self.status = "folgen"       # "folgen", "tanken", "warten"
        self.basis = (-150, -150)     # Außerhalb des Fensters oben links
        self.ladung = 0
    
    def folgen(self, ziel):
        
        if self.tankfuellstand <= 1:
            self.status = "rückkehr"
            return

        heli_mx = self.x + self.breite / 2
        heli_my = self.y + self.hoehe / 2
        ziel_mx = ziel.x + ziel.breite / 2
        ziel_my = ziel.y + ziel.hoehe / 2
        dx = ziel_mx - heli_mx
        dy = ziel_my - heli_my
        distanz = math.hypot(dx, dy)

        if distanz > 5:
            self.x += (dx / distanz) * self.speed
            self.y += (dy / distanz) * self.speed
            self.tankfuellstand -= 0.15
    
    def rückkehr(self):


        ziel_x, ziel_y = self.basis
        dy = ziel_y - self.y
        dx = ziel_x - self.x
        distanz = math.hypot(dx, dy)

        if distanz > 5:
            self.x += (dx / distanz) * self.speed
            self.y += (dy / distanz) * self.speed
        else:
        # Basis erreicht → jetzt tanken
            self.status = "tanken"

    def tanken(self):
        self.tankfuellstand += 0.5
        if self.tankfuellstand >= 100:
            self.tankfuellstand = 100
            self.status = "folgen"

        


class Tankstelle(PositionUndGroesse):
    def __init__(self, x, y, breite, hoehe, bilddatei=None):
        super().__init__(x, y, breite, hoehe, bilddatei)
        self.fuellstand = 0

class Lager(PositionUndGroesse):
    def __init__(self, x, y, breite, hoehe, bilddatei=None):
        super().__init__(x, y, breite, hoehe, bilddatei)
        self.fuellstand = 0

class Mine(PositionUndGroesse):
    def __init__(self, x, y, breite, hoehe, bilddatei=None):
        super().__init__(x, y, breite, hoehe, bilddatei)
        self.fuellstand = 0

# --- Initialisierung ---
pygame.init()

BREITE, HOEHE = 800, 600
screen = pygame.display.set_mode((BREITE, HOEHE))
pygame.display.set_caption("Transporter Spiel")

clock = pygame.time.Clock()

# --- Objekte mit eigenen PNGs aus dem Ordner 'bilder' ---
# Leg Beispiel-Dateinamen in 'bilder' ab: 'fahrzeug.png', 'helikopter.png', 'tankstelle.png', ...
fahrzeug = Fahrzeug(300, 300, 100, 100, bilddatei="LKW.png", speed=7)
helikopter = Helikopter(500, 100, 100, 100, bilddatei="Heli.png", speed=5)
tankstelle = Tankstelle(600, 50, 150, 150, bilddatei="Tanke.png")
lager = Lager(630, 400, 150, 150, bilddatei="Lager.png")
mine = Mine(50, 50, 150, 150, bilddatei="Mine.png")

# --- Farben ---
SCHWARZ   = (0, 0, 0)

font = pygame.font.SysFont(None, 36)

# --- Hauptschleife ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    
    if helikopter.status == "folgen":
       helikopter.folgen(fahrzeug)

    if helikopter.status == "rückkehr":
        helikopter.rückkehr()

    if helikopter.status == "tanken":
       helikopter.tanken()

    if fahrzeug.rect().colliderect(lager.rect()):
        if fahrzeug.ladung > 0:
            fahrzeug.ladung -= 0.3
            lager.fuellstand += 0.3 

    if fahrzeug.rect().colliderect(mine.rect()):
        if fahrzeug.ladung < 100:
            fahrzeug.ladung += 0.2

    if fahrzeug.rect().colliderect(tankstelle.rect()):
        if fahrzeug.tankfuellstand < 100:
            fahrzeug.tankfuellstand += 0.5

    if helikopter.rect().colliderect(fahrzeug.rect()):
        if fahrzeug.ladung > 0:
            fahrzeug.ladung -= 0.2
            helikopter.ladung += 0.2
            

            

    
    tasten = pygame.key.get_pressed()
    dx = dy = 0
    
    if (fahrzeug.tankfuellstand > 0):
        if tasten[pygame.K_LEFT]:
            dx = -fahrzeug.speed
        if tasten[pygame.K_RIGHT]:
            dx = fahrzeug.speed if dx == 0 else dx
        if tasten[pygame.K_UP]:
            dy = -fahrzeug.speed
        if tasten[pygame.K_DOWN]:
            dy = fahrzeug.speed if dy == 0 else dy

    fahrzeug.move(dx, dy, (BREITE, HOEHE))

# --- Zeichnen ---
    screen.fill(SCHWARZ)
    tankstelle.draw(screen)
    lager.draw(screen)
    mine.draw(screen)
    fahrzeug.draw(screen)
    helikopter.draw(screen)

    tank_wert = max(0, int(helikopter.tankfuellstand))
    tank_text = font.render(f"Heli-Tank: {tank_wert}", True, (255, 255, 0))
    screen.blit(tank_text, (300, 35))

    ladungs_wert = max(0, int(fahrzeug.ladung))
    ladungs_text = font.render(f"Ladung: {ladungs_wert}", True, (255, 255, 0))
    screen.blit(ladungs_text, (300, 570))

    lager_wert = max(0, int(lager.fuellstand))
    lager_text = font.render(f"Lager: {lager_wert}", True, (255, 255, 0))
    screen.blit(lager_text, (690, 300))

    tank_text = max(0, int(fahrzeug.tankfuellstand))
    tank_text = font.render(f"Fahrzeug-Tank: {tank_text}", True, (255, 255, 0))
    screen.blit(tank_text, (300, 540))

    tank_text = max(0, int(helikopter.ladung))
    tank_text = font.render(f"Heli-Ladung: {tank_text}", True, (255, 255, 0))
    screen.blit(tank_text, (300, 10))

    prüfe_spielende(screen, font)
    pygame.display.flip()
    clock.tick(60)


