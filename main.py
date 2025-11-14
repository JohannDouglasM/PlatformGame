# /// script
# dependencies = [
#   "raylib",
# ]
# ///

from pyray import * 
from raylib import *

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 1100
JUMP_FORCE = -200
MAX_SPEED = 200
ACCELERATION = 400  # How fast you accelerate to max speed
FRICTION = 1200  # How fast you decelerate when no input
TILE_SIZE = 16

# Level layout - each character is one tile
level1 = [  # Tutorial - Easy introductory level
    "                         ",
    "  P                      ",
    "####                     ",
    "                  ####   ",
    "        ####             ",
    "                       ##",
    "    #####                ",
    "                    #####",
    "  ####                   ",
    "            ######       ",
    "                         ",
    "      #####              ",
    "                   ######",
    "#########################",
    "                         ",
    "                         ",
]

level2 = [  # Wall Jump Tower - Vertical climbing
    "                         ",
    "                      ## ",
    "                      #  ",
    "    P              ####  ",
    "  ###                    ",
    "  #                   ## ",
    "  #                   #  ",
    "  #                ####  ",
    "  #           #           ",
    "  ##          #       ## ",
    "              #       #  ",
    "              #    ####  ",
    "              #          ",
    "              #       ## ",
    "#             #        #  ",
    "######################## ",
]

level3 = [  # Precision Platforming - Tight jumps
    "                         ",
    "      P                  ",
    "    ###                  ",
    "                         ",
    "          ##             ",
    "                ##       ",
    "       S               ##",
    "      ###         S      ",
    "                 ###     ",
    "   ##                    ",
    "            S            ",
    "          ####           ",
    "                    ##   ",
    "  ##  S                  ",
    "     ###            #####",
    "#########################",
]

level4 = [  # Spike Gauntlet - High difficulty
    "                         ",
    "  P                      ",
    "####                  ## ",
    "   SSS                #  ",
    "      ##           ####  ",
    "        S   S            ",
    "       ###S###        ## ",
    "                      #  ",
    "    S            S ####  ",
    "   ###          ###      ",
    "      S      S           ",
    "     ####  ####       ## ",
    "               SSSSS  #  ",
    "            ########  #  ",
    "   SSSSSSS            #  ",
    "#########################",
]

def load_level(level_data):
    platforms = []
    spikes = []
    player_spawn = None
    
    for row_idx, row in enumerate(level_data):
        for col_idx, tile in enumerate(row):
            x = col_idx * TILE_SIZE
            y = row_idx * TILE_SIZE
            
            if tile == '#':
                platforms.append(Platform(x, y, TILE_SIZE, TILE_SIZE))
            elif tile == 'S':
                spikes.append(Platform(x, y, TILE_SIZE, TILE_SIZE))
            elif tile == 'P':
                player_spawn = (x, y)
    
    return platforms, spikes, player_spawn

class Platform:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.spawnx = x
        self.spawny = y
        self.width = 12
        self.height = 12
        self.vx = 0  # velocity x
        self.vy = 0  # velocity y
        self.on_ground = False
        self.time_since_landed = 0
        self.jump_hold_time = 0
        self.on_wall = False
        self.wall_direction = 0 # -1 = left, 1 = right
        self.is_dead = False
        self.death_timer = 0
    
    def respawn(self):
        self.x = self.spawnx
        self.y = self.spawny
        self.vx = 0
        self.vy = 0
    
    def update(self, deltatime, platforms, spikes):
        # Handle death state
        if self.is_dead:
            self.death_timer -= deltatime
            if self.death_timer <= 0:
                self.respawn()
                self.is_dead = False
            return  # Don't process any other updates while dead
        
        # Horizontal movement with acceleration
        if is_key_down(KEY_A):
            self.vx -= ACCELERATION * deltatime
            #friction when moving opposite direction
            if self.vx > 0 and self.on_ground:
                self.vx -= FRICTION * deltatime
            if self.vx < -MAX_SPEED:
                self.vx = -MAX_SPEED
        elif is_key_down(KEY_D):
            self.vx += ACCELERATION * deltatime
            #friction when moving opposite direction
            if self.vx < 0 and self.on_ground:
                self.vx += FRICTION * deltatime
            if self.vx > MAX_SPEED:
                self.vx = MAX_SPEED
        else:
            # Apply friction when no input
            if self.on_ground:
                if self.vx > 0:
                    self.vx -= FRICTION * deltatime
                    if self.vx < 0:
                        self.vx = 0
                elif self.vx < 0:
                    self.vx += FRICTION * deltatime
                    if self.vx > 0:
                        self.vx = 0
        
        if self.on_ground:
            self.time_since_landed += deltatime
        else:
            self.time_since_landed = 0
    
        # Jump (from ground or wall)
        if is_key_pressed(KEY_SPACE):
            if self.on_ground:
                if self.time_since_landed < 0.05 and self.on_ground:
                    self.vy = JUMP_FORCE * 1.3
                else:
                    self.vy = JUMP_FORCE
            elif self.on_wall:
                self.vy = JUMP_FORCE * 0.9
                self.vx = -self.wall_direction * MAX_SPEED * 0.5
                
            
            self.jump_hold_time = 0
            self.on_ground = False
            self.on_wall = False

        # Track hold time
        if is_key_down(KEY_SPACE) and self.vy < 0:
            self.jump_hold_time += deltatime
        else:
            self.jump_hold_time = 0

        # Apply gravity - heavily reduced while holding space (up to 0.5s max)
        if is_key_down(KEY_SPACE) and self.vy < 0 and self.jump_hold_time < 0.5:
            self.vy += GRAVITY * 0.4 * deltatime  # very low gravity while holding
        else:
            self.vy += GRAVITY * deltatime  # full gravity when released or time limit hit
        
         # Move X
        self.on_wall = False  # Reset wall detection
        self.x += self.vx * deltatime
        player_rect = Rectangle(self.x, self.y, self.width, self.height)
    
        for platform in platforms:
            plat_rect = Rectangle(platform.x, platform.y, platform.width, platform.height)
            if check_collision_recs(player_rect, plat_rect):
                # Push out horizontally
                if self.vx > 0:  # moving right
                    self.x = platform.x - self.width
                    self.on_wall = True
                    self.wall_direction = 1
                elif self.vx < 0:  # moving left
                    self.x = platform.x + platform.width
                    self.on_wall = True
                    self.wall_direction = -1
                self.vx = 0
    
        # Move Y
        self.on_ground = False
        self.y += self.vy * deltatime
        player_rect = Rectangle(self.x, self.y, self.width, self.height)
    
        for platform in platforms:
            plat_rect = Rectangle(platform.x, platform.y, platform.width, platform.height)
            
            if check_collision_recs(player_rect, plat_rect):
                if self.vy > 0:  # falling or gravity
                    # Check if we're landing on top (player's bottom edge near platform's top)
                    if self.y + self.height > platform.y and self.y < platform.y:
                        self.y = platform.y - self.height
                        self.vy = 0
                        self.on_ground = True
                elif self.vy < 0:  # jumping up
                    # Check if hitting ceiling (player's top edge near platform's bottom)
                    if self.y < platform.y + platform.height and self.y > platform.y:
                        self.y = platform.y + platform.height
                        self.vy = 0
        
        # ADDED: Check if standing on ground (even if not currently colliding due to frame timing)
        feet_rect = Rectangle(self.x, self.y + self.height, self.width, 2)  # 2 pixel check below feet
        for platform in platforms:
            plat_rect = Rectangle(platform.x, platform.y, platform.width, platform.height)
            if check_collision_recs(feet_rect, plat_rect):
                self.on_ground = True
        
        # Check wall contact even when not moving (for wall sliding)
        if not self.on_ground:
            left_rect = Rectangle(self.x - 2, self.y, 2, self.height)
            right_rect = Rectangle(self.x + self.width, self.y, 2, self.height)
            for platform in platforms:
                plat_rect = Rectangle(platform.x, platform.y, platform.width, platform.height)
                if check_collision_recs(left_rect, plat_rect):
                    self.on_wall = True
                    self.wall_direction = -1
                elif check_collision_recs(right_rect, plat_rect):
                    self.on_wall = True
                    self.wall_direction = 1
        
        # Check spike collision
        player_rect = Rectangle(self.x, self.y, self.width, self.height)
        for spike in spikes:
            spike_rect = Rectangle(spike.x, spike.y, spike.width, spike.height)
            if check_collision_recs(player_rect, spike_rect):
                self.is_dead = True
                self.death_timer = 0.2
        
        # Death check - fell off bottom
        if self.y > SCREEN_HEIGHT or (self.x + self.width) < 0 or (self.x - self.width / 2) > SCREEN_WIDTH:
            self.is_dead = True
            self.death_timer = 0.2
    
    def draw(self):
        color = RED if self.is_dead else YELLOW
        draw_rectangle(int(self.x), int(self.y), self.width, self.height, color)

def main():
    init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "Platformer")
    set_target_fps(60)
    
    platforms, spikes, spawn = load_level(level2)
    player = Player(spawn[0], spawn[1])

    while not window_should_close():
        deltatime = get_frame_time()
        
        # Update
        player.update(deltatime, platforms, spikes)
        
        
        # Draw
        begin_drawing()
        clear_background(DARKBLUE)
        
        # Draw level
        for platform in platforms:
            draw_rectangle(platform.x, platform.y, platform.width, platform.height, DARKPURPLE)
        
        # Draw spikes
        for spike in spikes:
            draw_rectangle(spike.x, spike.y, spike.width, spike.height, BLACK)
        
        player.draw()
        
        # Instructions
        draw_text("A/D to move, SPACE to jump", 10, 10, 20, BLACK)
        
        end_drawing()
    
    close_window()
    

if __name__ == "__main__":
    main()