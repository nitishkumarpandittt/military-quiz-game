import pygame
from pygame import mixer
import os
import random
import csv
import button

mixer.init()
pygame.init()


SCREEN_WIDTH = 800
SCREEN_HEIGHT = int(SCREEN_WIDTH * 0.8)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Military Quiz')

#set framerate
clock = pygame.time.Clock()
FPS = 60

#define game variables
GRAVITY = 0.75
SCROLL_THRESH = 200
ROWS = 16
COLS = 150
TILE_SIZE = SCREEN_HEIGHT // ROWS
TILE_TYPES = 21
MAX_LEVELS = 4
screen_scroll = 0
bg_scroll = 0
level = 1
start_game = False
start_intro = False


#define player action variables
moving_left = False
moving_right = False
shoot = False
grenade = False
grenade_thrown = False


#load music and sounds
jump_fx = pygame.mixer.Sound('audio/jump.wav')
jump_fx.set_volume(0.05)
shot_fx = pygame.mixer.Sound('audio/shot.wav')
shot_fx.set_volume(0.05)
grenade_fx = pygame.mixer.Sound('audio/grenade.wav')
grenade_fx.set_volume(0.05)


#load images
#button images
start_img = pygame.image.load('img/start_btn.png').convert_alpha()
exit_img = pygame.image.load('img/exit_btn.png').convert_alpha()
restart_img = pygame.image.load('img/restart_btn.png').convert_alpha()
#background
pine1_img = pygame.image.load('img/Background/pine1.png').convert_alpha()
pine2_img = pygame.image.load('img/Background/pine2.png').convert_alpha()
mountain_img = pygame.image.load('img/Background/mountain.png').convert_alpha()
sky_img = pygame.image.load('img/Background/sky_cloud.png').convert_alpha()
#store tiles in a list
img_list = []
for x in range(TILE_TYPES):
	img = pygame.image.load(f'img/Tile/{x}.png')
	img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
	img_list.append(img)
#bullet
bullet_img = pygame.image.load('img/icons/bullet.png').convert_alpha()
#grenade
grenade_img = pygame.image.load('img/icons/grenade.png').convert_alpha()
#pick up boxes
health_box_img = pygame.image.load('img/icons/health_box.png').convert_alpha()
ammo_box_img = pygame.image.load('img/icons/ammo_box.png').convert_alpha()
grenade_box_img = pygame.image.load('img/icons/grenade_box.png').convert_alpha()
item_boxes = {
	'Health'	: health_box_img,
	'Ammo'		: ammo_box_img,
	'Grenade'	: grenade_box_img
}


#define colours
BG = (144, 201, 120)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
PINK = (235, 65, 54)

#define font
font = pygame.font.SysFont('Futura', 30)

def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))


def draw_bg():
	screen.fill(BG)
	width = sky_img.get_width()
	for x in range(5):
		screen.blit(sky_img, ((x * width) - bg_scroll * 0.5, 0))
		screen.blit(mountain_img, ((x * width) - bg_scroll * 0.6, SCREEN_HEIGHT - mountain_img.get_height() - 300))
		screen.blit(pine1_img, ((x * width) - bg_scroll * 0.7, SCREEN_HEIGHT - pine1_img.get_height() - 150))
		screen.blit(pine2_img, ((x * width) - bg_scroll * 0.8, SCREEN_HEIGHT - pine2_img.get_height()))


#function to reset level
def reset_level():
	enemy_group.empty()
	bullet_group.empty()
	grenade_group.empty()
	explosion_group.empty()
	item_box_group.empty()
	decoration_group.empty()
	water_group.empty()
	exit_group.empty()

	#create empty tile list
	data = []
	for row in range(ROWS):
		r = [-1] * COLS
		data.append(r)

	return data




class Soldier(pygame.sprite.Sprite):
	def __init__(self, char_type, x, y, scale, speed, ammo, grenades):
		pygame.sprite.Sprite.__init__(self)
		self.alive = True
		self.char_type = char_type
		self.speed = speed
		self.ammo = ammo
		self.start_ammo = ammo
		self.shoot_cooldown = 0
		self.grenades = grenades
		self.health = 100
		self.max_health = self.health
		self.direction = 1
		self.vel_y = 0
		self.jump = False
		self.in_air = True
		self.flip = False
		self.animation_list = []
		self.frame_index = 0
		self.action = 0
		self.update_time = pygame.time.get_ticks()
		#ai specific variables
		self.move_counter = 0
		self.vision = pygame.Rect(0, 0, 150, 20)
		self.idling = False
		self.idling_counter = 0
		self.score = 0
		
		#load all images for the players
		animation_types = ['Idle', 'Run', 'Jump', 'Death']
		for animation in animation_types:
			#reset temporary list of images
			temp_list = []
			#count number of files in the folder
			num_of_frames = len(os.listdir(f'img/{self.char_type}/{animation}'))
			for i in range(num_of_frames):
				img = pygame.image.load(f'img/{self.char_type}/{animation}/{i}.png').convert_alpha()
				img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
				temp_list.append(img)
			self.animation_list.append(temp_list)

		self.image = self.animation_list[self.action][self.frame_index]
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)
		self.width = self.image.get_width()
		self.height = self.image.get_height()


	def update(self):
		self.update_animation()
		self.check_alive()
		#update cooldown
		if self.shoot_cooldown > 0:
			self.shoot_cooldown -= 1

	


	def move(self, moving_left, moving_right):
		#reset movement variables
		screen_scroll = 0
		dx = 0
		dy = 0

		#assign movement variables if moving left or right
		if moving_left:
			dx = -self.speed
			self.flip = True
			self.direction = -1
		if moving_right:
			dx = self.speed
			self.flip = False
			self.direction = 1

		#jump
		if self.jump == True and self.in_air == False:
			self.vel_y = -13
			self.jump = False
			self.in_air = True

		#apply gravity
		self.vel_y += GRAVITY
		if self.vel_y > 10:
			self.vel_y
		dy += self.vel_y

		#check for collision
		for tile in world.obstacle_list:
			#check collision in the x direction
			if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
				dx = 0
				#if the ai has hit a wall then make it turn around
				if self.char_type == 'enemy':
					self.direction *= -1
					self.move_counter = 0
			#check for collision in the y direction
			if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
				#check if below the ground, i.e. jumping
				if self.vel_y < 0:
					self.vel_y = 0
					dy = tile[1].bottom - self.rect.top
				#check if above the ground, i.e. falling
				elif self.vel_y >= 0:
					self.vel_y = 0
					self.in_air = False
					dy = tile[1].top - self.rect.bottom


		#check for collision with water
		if pygame.sprite.spritecollide(self, water_group, False):
			self.health = 0

		#check for collision with exit
		level_complete = False
		if pygame.sprite.spritecollide(self, exit_group, False):
			level_complete = True

		#check if fallen off the map
		if self.rect.bottom > SCREEN_HEIGHT:
			self.health = 0


		#check if going off the edges of the screen
		if self.char_type == 'player':
			if self.rect.left + dx < 0 or self.rect.right + dx > SCREEN_WIDTH:
				dx = 0

		#update rectangle position
		self.rect.x += dx
		self.rect.y += dy

		#update scroll based on player position
		if self.char_type == 'player':
			if (self.rect.right > SCREEN_WIDTH - SCROLL_THRESH and bg_scroll < (world.level_length * TILE_SIZE) - SCREEN_WIDTH)\
				or (self.rect.left < SCROLL_THRESH and bg_scroll > abs(dx)):
				self.rect.x -= dx
				screen_scroll = -dx

		return screen_scroll, level_complete

	def shoot(self):
		if self.shoot_cooldown == 0 and self.ammo > 0:
			self.shoot_cooldown = 20
			bullet = Bullet(self.rect.centerx + (0.75 * self.rect.size[0] * self.direction), self.rect.centery, self.direction)
			bullet_group.add(bullet)
			#reduce ammo
			self.ammo -= 1
			shot_fx.play()


	def ai(self):
		if self.alive and player.alive:
			if self.idling == False and random.randint(1, 200) == 1:
				self.update_action(0)#0: idle
				self.idling = True
				self.idling_counter = 50
			#check if the ai in near the player
			if self.vision.colliderect(player.rect):
				#stop running and face the player
				self.update_action(0)#0: idle
				#shoot
				self.shoot()
			else:
				if self.idling == False:
					if self.direction == 1:
						ai_moving_right = True
					else:
						ai_moving_right = False
					ai_moving_left = not ai_moving_right
					self.move(ai_moving_left, ai_moving_right)
					self.update_action(1)#1: run
					self.move_counter += 1
					#update ai vision as the enemy moves
					self.vision.center = (self.rect.centerx + 75 * self.direction, self.rect.centery)

					if self.move_counter > TILE_SIZE:
						self.direction *= -1
						self.move_counter *= -1
				else:
					self.idling_counter -= 1
					if self.idling_counter <= 0:
						self.idling = False

		#scroll
		self.rect.x += screen_scroll


	def update_animation(self):
		#update animation
		ANIMATION_COOLDOWN = 100
		#update image depending on current frame
		self.image = self.animation_list[self.action][self.frame_index]
		#check if enough time has passed since the last update
		if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
			self.update_time = pygame.time.get_ticks()
			self.frame_index += 1
		#if the animation has run out the reset back to the start
		if self.frame_index >= len(self.animation_list[self.action]):
			if self.action == 3:
				self.frame_index = len(self.animation_list[self.action]) - 1
			else:
				self.frame_index = 0



	def update_action(self, new_action):
		# Check if the new action is different from the previous one
		if new_action != self.action:
			self.action = new_action
			# Update the animation settings
			self.frame_index = 0
			self.update_time = pygame.time.get_ticks()



	def check_alive(self):
		if self.health <= 0:
			if self.alive:  # Only trigger once when the enemy dies
				if self.char_type == 'enemy':  # Check if this is an enemy
					player.score += 5  # Increase player's score
					# Activate the next question when an enemy is killed
					global current_question_index
					if current_question_index < len(questions):
						activate_question()
			self.health = 0
			self.speed = 0
			self.alive = False
			self.update_action(3)


	def draw(self):
		screen.blit(pygame.transform.flip(self.image, self.flip, False), self.rect)


class World():
	def __init__(self):
		self.obstacle_list = []

	def process_data(self, data):
		self.level_length = len(data[0])
		#iterate through each value in level data file
		for y, row in enumerate(data):
			for x, tile in enumerate(row):
				if tile >= 0:
					img = img_list[tile]
					img_rect = img.get_rect()
					img_rect.x = x * TILE_SIZE
					img_rect.y = y * TILE_SIZE
					tile_data = (img, img_rect)
					if tile >= 0 and tile <= 8:
						self.obstacle_list.append(tile_data)
					elif tile >= 9 and tile <= 10:
						water = Water(img, x * TILE_SIZE, y * TILE_SIZE)
						water_group.add(water)
					elif tile >= 11 and tile <= 14:
						decoration = Decoration(img, x * TILE_SIZE, y * TILE_SIZE)
						decoration_group.add(decoration)
					elif tile == 15:#create player
						player = Soldier('player', x * TILE_SIZE, y * TILE_SIZE, 1.65, 5, 20, 5)
						health_bar = HealthBar(10, 10, player.health, player.health)
					elif tile == 16:#create enemies
						enemy = Soldier('enemy', x * TILE_SIZE, y * TILE_SIZE, 1.65, 2, 20, 0)
						enemy_group.add(enemy)
					elif tile == 17:#create ammo box
						item_box = ItemBox('Ammo', x * TILE_SIZE, y * TILE_SIZE)
						item_box_group.add(item_box)
					elif tile == 18:#create grenade box
						item_box = ItemBox('Grenade', x * TILE_SIZE, y * TILE_SIZE)
						item_box_group.add(item_box)
					elif tile == 19:#create health box
						item_box = ItemBox('Health', x * TILE_SIZE, y * TILE_SIZE)
						item_box_group.add(item_box)
					elif tile == 20:#create exit
						exit = Exit(img, x * TILE_SIZE, y * TILE_SIZE)
						exit_group.add(exit)

		return player, health_bar


	def draw(self):
		for tile in self.obstacle_list:
			tile[1][0] += screen_scroll
			screen.blit(tile[0], tile[1])


class Decoration(pygame.sprite.Sprite):
	def __init__(self, img, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = img
		self.rect = self.image.get_rect()
		self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

	def update(self):
		self.rect.x += screen_scroll


class Water(pygame.sprite.Sprite):
	def __init__(self, img, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = img
		self.rect = self.image.get_rect()
		self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

	def update(self):
		self.rect.x += screen_scroll

class Exit(pygame.sprite.Sprite):
	def __init__(self, img, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = img
		self.rect = self.image.get_rect()
		self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

	def update(self):
		self.rect.x += screen_scroll


class ItemBox(pygame.sprite.Sprite):
	def __init__(self, item_type, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.item_type = item_type
		self.image = item_boxes[self.item_type]
		self.rect = self.image.get_rect()
		self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))


	def update(self):
		#scroll
		self.rect.x += screen_scroll
		#check if the player has picked up the box
		if pygame.sprite.collide_rect(self, player):
			#check what kind of box it was
			if self.item_type == 'Health':
				player.health += 25
				if player.health > player.max_health:
					player.health = player.max_health
			elif self.item_type == 'Ammo':
				player.ammo += 15
			elif self.item_type == 'Grenade':
				player.grenades += 3
			#delete the item box
			self.kill()


class HealthBar():
	def __init__(self, x, y, health, max_health):
		self.x = x
		self.y = y
		self.health = health
		self.max_health = max_health

	def draw(self, health):
		#update with new health
		self.health = health
		#calculate health ratio
		ratio = self.health / self.max_health
		pygame.draw.rect(screen, BLACK, (self.x - 2, self.y - 2, 154, 24))
		pygame.draw.rect(screen, RED, (self.x, self.y, 150, 20))
		pygame.draw.rect(screen, GREEN, (self.x, self.y, 150 * ratio, 20))


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        pygame.sprite.Sprite.__init__(self)
        self.speed = 10
        self.image = bullet_img
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.direction = direction

    def update(self):
        # Move bullet
        self.rect.x += (self.direction * self.speed) + screen_scroll
        # Check if bullet has gone off screen
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()
        # Check for collision with level
        for tile in world.obstacle_list:
            if tile[1].colliderect(self.rect):
                self.kill()

        # Check collision with characters
        if pygame.sprite.spritecollide(player, bullet_group, False):
            if player.alive:
                player.health -= 5
                self.kill()
        for enemy in enemy_group:
            if pygame.sprite.spritecollide(enemy, bullet_group, False):
                if enemy.alive:
                    enemy.health -= 25
                    self.kill()



class Grenade(pygame.sprite.Sprite):
	def __init__(self, x, y, direction):
		pygame.sprite.Sprite.__init__(self)
		self.timer = 100
		self.vel_y = -11
		self.speed = 7
		self.image = grenade_img
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)
		self.width = self.image.get_width()
		self.height = self.image.get_height()
		self.direction = direction

	def update(self):
		self.vel_y += GRAVITY
		dx = self.direction * self.speed
		dy = self.vel_y

		#check for collision with level
		for tile in world.obstacle_list:
			#check collision with walls
			if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
				self.direction *= -1
				dx = self.direction * self.speed
			#check for collision in the y direction
			if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
				self.speed = 0
				#check if below the ground, i.e. thrown up
				if self.vel_y < 0:
					self.vel_y = 0
					dy = tile[1].bottom - self.rect.top
				#check if above the ground, i.e. falling
				elif self.vel_y >= 0:
					self.vel_y = 0
					dy = tile[1].top - self.rect.bottom	


		#update grenade position
		self.rect.x += dx + screen_scroll
		self.rect.y += dy

		#countdown timer
		self.timer -= 1
		if self.timer <= 0:
			self.kill()
			grenade_fx.play()
			explosion = Explosion(self.rect.x, self.rect.y, 0.5)
			explosion_group.add(explosion)
			#do damage to anyone that is nearby
			if abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 2 and \
				abs(self.rect.centery - player.rect.centery) < TILE_SIZE * 2:
				player.health -= 50
			for enemy in enemy_group:
				if abs(self.rect.centerx - enemy.rect.centerx) < TILE_SIZE * 2 and \
					abs(self.rect.centery - enemy.rect.centery) < TILE_SIZE * 2:
					enemy.health -= 50



class Explosion(pygame.sprite.Sprite):
	def __init__(self, x, y, scale):
		pygame.sprite.Sprite.__init__(self)
		self.images = []
		for num in range(1, 6):
			img = pygame.image.load(f'img/explosion/exp{num}.png').convert_alpha()
			img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
			self.images.append(img)
		self.frame_index = 0
		self.image = self.images[self.frame_index]
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)
		self.counter = 0


	def update(self):
		#scroll
		self.rect.x += screen_scroll

		EXPLOSION_SPEED = 4
		#update explosion amimation
		self.counter += 1

		if self.counter >= EXPLOSION_SPEED:
			self.counter = 0
			self.frame_index += 1
			#if the animation is complete then delete the explosion
			if self.frame_index >= len(self.images):
				self.kill()
			else:
				self.image = self.images[self.frame_index]


class ScreenFade():
	def __init__(self, direction, colour, speed):
		self.direction = direction
		self.colour = colour
		self.speed = speed
		self.fade_counter = 0


	def fade(self):
		fade_complete = False
		self.fade_counter += self.speed
		if self.direction == 1:#whole screen fade
			pygame.draw.rect(screen, self.colour, (0 - self.fade_counter, 0, SCREEN_WIDTH // 2, SCREEN_HEIGHT))
			pygame.draw.rect(screen, self.colour, (SCREEN_WIDTH // 2 + self.fade_counter, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
			pygame.draw.rect(screen, self.colour, (0, 0 - self.fade_counter, SCREEN_WIDTH, SCREEN_HEIGHT // 2))
			pygame.draw.rect(screen, self.colour, (0, SCREEN_HEIGHT // 2 +self.fade_counter, SCREEN_WIDTH, SCREEN_HEIGHT))
		if self.direction == 2:#vertical screen fade down
			pygame.draw.rect(screen, self.colour, (0, 0, SCREEN_WIDTH, 0 + self.fade_counter))
		if self.fade_counter >= SCREEN_WIDTH:
			fade_complete = True

		return fade_complete


#create screen fades
intro_fade = ScreenFade(1, BLACK, 4)
death_fade = ScreenFade(2, PINK, 4)

class Question:
    def __init__(self, question, choices, correct_choice, time_limit):
        self.question = question
        self.choices = choices
        self.correct_choice = correct_choice
        self.selected_choice = None
        self.font = pygame.font.SysFont('Futura', 24)
        self.active = False
        self.time_limit = time_limit
        self.start_time = None

    def display(self):
        if not self.active:
            return

        # Display question (centered)
        question_surface = self.font.render(self.question, True, WHITE)
        question_rect = question_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(question_surface, question_rect)

        # Display choices (left-aligned)
        for i, choice in enumerate(self.choices):
            choice_surface = self.font.render(f"{i + 1}. {choice}", True, WHITE)
            choice_rect = choice_surface.get_rect(topleft=(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50 + i * 30))
            screen.blit(choice_surface, choice_rect)

        # Display timer (centered)
        time_left = max(0, self.time_limit - (pygame.time.get_ticks() - self.start_time) // 1000)
        timer_surface = self.font.render(f"Time left: {time_left}s", True, WHITE)
        timer_rect = timer_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        screen.blit(timer_surface, timer_rect)

        # Check if time is up
        if time_left <= 0:
            print("Time's up!")
            global wrong_answer
            wrong_answer = True  # Set the flag to show the restart screen
            self.deactivate()

    def check_answer(self, choice_index):
        return choice_index == self.correct_choice

    def activate(self):
        self.active = True
        self.start_time = pygame.time.get_ticks()

    def deactivate(self):
        self.active = False

# Create buttons before the main loop
start_button = button.Button(SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 - 150, start_img, 1)
exit_button = button.Button(SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT // 2 + 50, exit_img, 1)
restart_button = button.Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50, restart_img, 2)

# Create sprite groups
enemy_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
grenade_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
item_box_group = pygame.sprite.Group()
decoration_group = pygame.sprite.Group()
water_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()

# Create empty tile list
world_data = []
for row in range(ROWS):
    r = [-1] * COLS
    world_data.append(r)

# Load in level data and create world
with open(f'level{level}_data.csv', newline='') as csvfile:
    reader = csv.reader(csvfile, delimiter=',')
    for x, row in enumerate(reader):
        for y, tile in enumerate(row):
            world_data[x][y] = int(tile)
world = World()
player, health_bar = world.process_data(world_data)

# Define question sets for each level
level_questions = {
    1: [
		# 45s
		Question("What is the capital of India?", ["Paris", "Delhi", "Berlin", "Madrid"], 1, 45),
		Question("Who is the current Chief of Army Staff (COAS) of India?", ["Gen Anil Joshi", "Gen Bipin Rawat", "Gen Upendra Dwivedi", "Gen MM Naravane"], 2, 45),
		Question("Who is the current Chief of Naval Staff of India?", ["Admiral Anil Joshi", "Admiral Bipin Rawat", "Admiral Upendra Dwivedi", "Admiral Dinesh K Tripathi"], 2, 45),
		Question("Who is the current Chief of Air Staff  of India?", ["Air Chief Marshal Amar Preet Singh", "Vice Marshal Bipin Rawat", "Gen Upendra Dwivedi", "Marshal MM Naravane"], 0, 45),
		Question("Who is the current Chief of Defence Staff (CDS) of India?", ["Gen Anil Joshi", "Gen Bipin Rawat", "Gen Upendra Dwivedi", "Gen MM Naravane"], 1, 45),
		Question("How should a unit move tactically across open desert terrain?", ["In a single file", "In a staggered formation", "In a close-packed formation", "In a diamond formation"], 1, 45),
		# 30s 
		Question("What is the effective range of the INSAS rifle?", ["300 meters", "400 meters", "500 meters", "600 meters"], 1, 30),
		Question("Which formation is commonly used by infantry sections for rapid movement?", ["Line formation", "Column formation", "Wedge formation", "Echelon formation"], 1, 30),
		Question("What is the best response to an enemy ambush in open terrain?", ["Stand and return fire", "Scatter in all directions", "Counter Ambush drill", "Drop to the ground and take cover"], 2, 30),
		Question("How do you call for artillery support?", ["Use hand signals", "Send a messenger", "Use a radio with a fire mission format", "Fire tracer rounds to mark targets"], 2, 30),
		# 15s
		Question("Why is camouflage important in desert warfare?", ["To avoid heat exhaustion", "To blend with the terrain and avoid detection", "To carry more water supplies", "To navigate sand dunes better"], 1, 15),
		Question("What is the greatest environmental threat in desert operations?", ["Extreme cold", "Heavy rainfall", "Sandstorms and dehydration", "Dense fog"], 2, 15),
    ],
    2: [
		# 45s
        Question("What is the biggest challenge in mountain warfare?", ["Logistics and acclimatization", "Lack of camouflage options", "Limited weapon effectiveness", "Enemy reinforcements"], 0, 45),
		Question("Why are mortars effective in mountain warfare?", ["They can be carried easily in rough terrain", "They provide indirect fire over ridgelines", "They require minimal crew", "They can be used at close range"], 1, 45),
		Question("What is the best formation for moving through dense jungle terrain?", ["Column Formation", "Extended Line Formation", "Diamond Formation", "Echelon Formation"], 0, 45),
		Question("Why is noise discipline critical in jungle operations?", ["To conserve energy", "To avoid alerting enemy forces", "To prevent friendly fire incidents", "To help with navigation"], 1, 45),
		Question("What is the primary threat in jungle warfare?", ["Enemy snipers", "Ambushes and environmental hazards", "Supply chain disruptions", "Inaccurate maps"], 1, 45),
		Question("How do you cross a river in a jungle environment?", ["Walk directly across at the narrowest point", "Use a rope bridge or floating bridge", "Swim across in groups", "Avoid river crossings entirely"], 1, 45),
		# 30s
		Question("What is the name of the joint military exercise between India and the Maldives?", ["Mitra Shakti", "Ekuverin", "Yudh Abhyas", "Garuda Shakti"], 1, 30),
		Question("Which air defense system is India procuring from Russia?", ["THAAD", "S-400", "Iron Dome", "Patriot"], 1, 30),
		Question("What is the primary role of the Apache AH-64E helicopter in the Indian Army?", ["Transport", "Reconnaissance", "Attack", "Medical Evacuation"], 2, 30),
		Question("In mountain warfare, what is the recommended acclimatization period for altitudes above 3,000 meters?", ["1-2 days", "3-5 days", "6-8 days", "9-11 days"], 1, 30),
		# 15s
		Question("Which of the following is a key principle of counterinsurgency operations?", ["Heavy artillery usage", "Winning hearts and minds", "Establishing large bases", "Conducting frontal assaults"], 1, 15),
		Question("What is the primary challenge for soldiers operating in a desert environment?", ["Extreme cold", "Lack of vegetation", "Heat and dehydration", "Heavy rainfall"], 2, 15),
    ],
    3: [
		# 45s
		Question("What is the best time for movement in a desert to avoid heat exhaustion?", ["Morning", "Midday", "Evening", "Night"], 3, 45),
		Question("What is the most effective way to prevent dehydration in a desert environment?", ["Drink large amounts of water at once", "Sip water consistently throughout the day", "Drink only when thirsty", "Avoid drinking too much water"], 1, 45),
		Question("Why is vehicle maintenance crucial in desert operations?", ["Dust and sand can clog engines", "Desert roads are smooth and easy", "No resupply is needed", "The desert climate is predictable"], 0, 45),
		Question("What is the best defensive strategy in mountain warfare?", ["Consolidate at lower altitudes", "Hold high ground and dominate ridgelines", "Move in large formations", "Avoid engagement"], 1, 45),
		Question("Which of the following is a major navigation challenge in desert terrain?", ["Too many trees", "Lack of prominent landmarks", "Steep mountains", "Frequent river crossings"], 1, 45),
		Question("What type of footwear is recommended for desert operations?", ["Jungle boots", "Heavy steel-toe boots", "Lightweight, breathable desert boots", "Running shoes"], 2, 45),
		# 30s
		Question("What is the primary role of an Infantry Fighting Vehicle (IFV) like the BMP-2 in desert combat?", ["Close air support", "Rapid troop deployment and fire support", "Sniper operations", "Naval reconnaissance"], 1, 30),
		Question("What is the biggest challenge for soldiers operating in mountainous terrain?", ["Logistics and acclimatization", "Flat and open battlefields", "Lack of enemy cover", "Excessive rainfall"], 0, 30),
		Question("What is the recommended acclimatization period for altitudes above 3,000 meters?", ["1-2 days", "3-5 days", "6-8 days", "9-11 days"], 1, 30),
		Question("Which of the following is a key factor in mountain warfare?", ["Use of heavy artillery", "Mobility and altitude adaptation", "Fast vehicle movement", "Lack of aerial threats"], 1, 30),
		# 15s
		Question("What is the primary reason soldiers suffer from Acute Mountain Sickness (AMS)?", ["Low oxygen levels", "Lack of hydration", "Excessive exercise", "Cold weather"], 0, 15),
		Question("What type of transport is commonly used for logistics in high-altitude warfare?", ["Armored vehicles", "Pack animals and helicopters", "High-speed trucks", "Bullet trains"], 1, 15),
	],
	4: [
		# 45s
		Question("Which of the following is a key factor in maintaining body heat in extreme cold conditions?", ["Wearing multiple layers", "Drinking ice water", "Moving continuously", "Reducing food intake"], 0, 45),
		Question("Which Indian military operation was focused on high-altitude warfare in Kargil?", ["Operation Parakram", "Operation Meghdoot", "Operation Vijay", "Operation Trident"], 2, 45),
		Question("Which of the following weapons is most effective in mountain warfare?", ["Tanks", "Mortars and high-angle artillery", "Machine guns", "Naval cannons"], 1, 45),
		Question("What is the full form of MGL?", ["Multiple Gun Launcher", "Multi-Grenade Launcher", "Medium Grade Launcher", "Mortar Grenade Launcher"], 1, 45),
		Question("Which caliber ammunition is commonly used in a Light Machine Gun (LMG)?", ["5.56mm", "7.62mm", "9mm", "12.7mm"], 1, 45),
		Question("What is the primary purpose of a Rocket Launcher (RL) in an infantry battalion?", ["Anti-tank warfare", "Sniper operations", "Close-quarters combat", "Air defense"], 0, 45),
		# 30s
		Question("Which of the following is an advantage of an LMG over an assault rifle?", ["Better accuracy", "Higher fire rate", "Longer range and sustained fire", "Easier to carry"], 2, 30),
		Question("What type of ammunition is used in an Under Barrel Grenade Launcher (UBGL)?", ["5.56mm", "7.62mm", "40mm grenade", "12 gauge"], 2, 30),
		Question("What is the effective range of a Rocket Launcher (RL)?", ["50 meters", "200 meters", "500 meters", "800 meters"], 2, 30),
		Question("Which of these is a shoulder-fired anti-tank weapon?", ["MGL", "UBGL", "RL", "INSAS"], 2, 30),
		# 15s
		Question("What is the main purpose of a Multi-Grenade Launcher (MGL)?", ["Direct rifle fire", "Explosive fire support", "Hand-to-hand combat", "Air defense"], 1, 15),
		Question("How many pers are there in a infantry section)?", ["6", "8", "10", "12"], 2, 15)
	],
}

# Initialize questions for the current level
questions = level_questions[level]

# Initialize the current question index
current_question_index = 0

# Add a flag to indicate when the player has answered incorrectly
wrong_answer = False

def restart_level():
    global world_data, world, player, health_bar, bg_scroll, screen_scroll, current_question_index, questions
    world_data = reset_level()
    # Reset scrolling variables
    bg_scroll = 0
    screen_scroll = 0
    # Reset question index
    current_question_index = 0
    # Deactivate any active question
    for question in questions:
        question.deactivate()
    # Load in level data and create world
    with open(f'level{level}_data.csv', newline='') as csvfile:
        reader = csv.reader(csvfile, delimiter=',')
        for x, row in enumerate(reader):
            for y, tile in enumerate(row):
                world_data[x][y] = int(tile)
    world = World()
    player, health_bar = world.process_data(world_data)
    player.score = 0  # Reset score
    # Reinitialize questions for the current level
    questions = level_questions.get(level, [])

def activate_question():
    global moving_left, moving_right, shoot, grenade, grenade_thrown
    questions[current_question_index].activate()
    # Set player state to idle
    moving_left = False
    moving_right = False
    shoot = False
    grenade = False
    grenade_thrown = False
    player.update_action(0)  # 0: idle

run = True
while run:
    clock.tick(FPS)

    if start_game == False:
        # Draw menu
        screen.fill(BG)
        # Add buttons
        if start_button.draw(screen):
            start_game = True
            start_intro = True
        if exit_button.draw(screen):
            run = False
    else:
        # Update background
        draw_bg()
        # Draw world map
        world.draw()
        # Show score
        draw_text(f'SCORE: {player.score}', font, WHITE, 650, 10)
        # Show player health
        health_bar.draw(player.health)
        # Show ammo
        draw_text('AMMO: ', font, WHITE, 10, 35)
        for x in range(player.ammo):
            screen.blit(bullet_img, (90 + (x * 10), 40))
        # Show grenades
        draw_text('GRENADES: ', font, WHITE, 10, 60)
        for x in range(player.grenades):
            screen.blit(grenade_img, (135 + (x * 15), 60))

        player.update()
        player.draw()

        for enemy in enemy_group:
            enemy.ai()
            enemy.update()
            enemy.draw()

        # Update and draw groups
        bullet_group.update()
        grenade_group.update()
        explosion_group.update()
        item_box_group.update()
        decoration_group.update()
        water_group.update()
        exit_group.update()
        bullet_group.draw(screen)
        grenade_group.draw(screen)
        explosion_group.draw(screen)
        item_box_group.draw(screen)
        decoration_group.draw(screen)
        water_group.draw(screen)
        exit_group.draw(screen)

        # Show intro
        if start_intro == True:
            if intro_fade.fade():
                start_intro = False
                intro_fade.fade_counter = 0

        # Update player actions
        if player.alive:
            # Shoot bullets
            if shoot:
                player.shoot()
            # Throw grenades
            elif grenade and grenade_thrown == False and player.grenades > 0:
                grenade = Grenade(player.rect.centerx + (0.5 * player.rect.size[0] * player.direction),\
                            player.rect.top, player.direction)
                grenade_group.add(grenade)
                # Reduce grenades
                player.grenades -= 1
                grenade_thrown = True
            if player.in_air:
                player.update_action(2)  # 2: jump
            elif moving_left or moving_right:
                player.update_action(1)  # 1: run
            else:
                player.update_action(0)  # 0: idle
            screen_scroll, level_complete = player.move(moving_left, moving_right)
            bg_scroll -= screen_scroll
            # Check if player has completed the level
            if level_complete and player.score >= 60:
                start_intro = True
                level += 1
                if level > MAX_LEVELS:
                    level = 1  # Reset to level 1 if the maximum level is exceeded
                bg_scroll = 0
                restart_level()
        else:
            screen_scroll = 0
            if death_fade.fade():
                if restart_button.draw(screen):
                    death_fade.fade_counter = 0
                    start_intro = True
                    bg_scroll = 0
                    restart_level()

    # Handle input for question
    if current_question_index < len(questions) and questions[current_question_index].active:
        questions[current_question_index].display()
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    if questions[current_question_index].check_answer(0):
                        print("Correct!")
                        questions[current_question_index].deactivate()
                        current_question_index += 1
                    else:
                        print("Wrong!")
                        wrong_answer = True  # Set the flag instead of restarting
                elif event.key == pygame.K_2:
                    if questions[current_question_index].check_answer(1):
                        print("Correct!")
                        questions[current_question_index].deactivate()
                        current_question_index += 1
                    else:
                        print("Wrong!")
                        wrong_answer = True  # Set the flag instead of restarting
                elif event.key == pygame.K_3:
                    if questions[current_question_index].check_answer(2):
                        print("Correct!")
                        questions[current_question_index].deactivate()
                        current_question_index += 1
                    else:
                        print("Wrong!")
                        wrong_answer = True  # Set the flag instead of restarting
                elif event.key == pygame.K_4:
                    if questions[current_question_index].check_answer(3):
                        print("Correct!")
                        questions[current_question_index].deactivate()
                        current_question_index += 1
                    else:
                        print("Wrong!")
                        wrong_answer = True  # Set the flag instead of restarting
            if event.type == pygame.QUIT:
                run = False
    else:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a:
                    moving_left = True
                if event.key == pygame.K_d:
                    moving_right = True
                if event.key == pygame.K_SPACE:
                    shoot = True
                if event.key == pygame.K_q:
                    grenade = True
                if event.key == pygame.K_w and player.alive:
                    player.jump = True
                    jump_fx.play()
                if event.key == pygame.K_ESCAPE:
                    run = False
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a:
                    moving_left = False
                if event.key == pygame.K_d:
                    moving_right = False
                if event.key == pygame.K_SPACE:
                    shoot = False
                if event.key == pygame.K_q:
                    grenade = False
                    grenade_thrown = False

    # Handle wrong answer scenario
    if wrong_answer:
        screen_scroll = 0
        if death_fade.fade():
            if restart_button.draw(screen):
                death_fade.fade_counter = 0
                start_intro = True
                bg_scroll = 0
                restart_level()
                wrong_answer = False  # Reset the flag after restarting

    pygame.display.update()

pygame.quit()