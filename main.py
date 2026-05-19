import pygame
import os
import random

# -----------------------------
# INIT
# -----------------------------
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Blackjack")

font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 60)
chip_font = pygame.font.SysFont(None, 32)

# -----------------------------
# VARIABLES
# -----------------------------
DEAL_DELAY = 500
bet_screen = True
bet = 0

chips = 1000
bankrupt = False

game_over = False
show_dealer = False
end_message = ""

insurance_screen = False
insurance_hit = False
insurance_error = ""
insurance_bet = 0

player_locked = False

# -----------------------------
# CUT CARD FUNCTIONS
# -----------------------------
cut_triggered = False
cut_position = 0

def set_cut_card():
    global CUT_CARD_PERCENT, cut_position
    CUT_CARD_PERCENT = random.uniform(0.25, 0.35)
    cut_position = int(len(deck) * CUT_CARD_PERCENT)

def check_cut_card():
    global cut_triggered
    if len(deck) <= cut_position:
        cut_triggered = True

def reshuffle_deck():
    global deck, cut_triggered
    deck = [(r, s) for s in suits for r in ranks]
    random.shuffle(deck)
    set_cut_card()
    cut_triggered = False

# -----------------------------
# LOAD ASSETS
# -----------------------------
card_folder = "assets/cards"
card_images = {}

card_back = pygame.image.load("assets/cards/card_back.png")
card_back = pygame.transform.scale(card_back, (96, 144))

table_img = pygame.image.load("assets/cards/table.jpg")
table_img = pygame.transform.scale(table_img, (WIDTH, HEIGHT))

suits = ["hearts", "diamonds", "clubs", "spades"]
ranks = ["2","3","4","5","6","7","8","9","10","Jack","Queen","King","Ace"]

for suit in suits:
    for rank in ranks:
        key = f"{rank}_of_{suit}"
        path = os.path.join(card_folder, f"{key}.png")
        img = pygame.image.load(path)

        w, h = img.get_size()
        new_w = 100
        new_h = int(h * (new_w / w))
        card_images[key] = pygame.transform.scale(img, (new_w, new_h))

card_values = {
    "2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"10":10,
    "Jack":10,"Queen":10,"King":10,"Ace":11
}

# -----------------------------
# GAMEPLAY BUTTONS
# -----------------------------
hit_rect = pygame.Rect(1100, 610, 100, 50)
stand_rect = pygame.Rect(1100, 540, 100, 50)
double_rect = pygame.Rect(1100, 470, 100, 50)

play_again_rect = pygame.Rect(560, 400, 180, 60)

insurance_yes_rect = pygame.Rect(450, 350, 120, 60)
insurance_no_rect = pygame.Rect(700, 350, 120, 60)

chip1_rect = pygame.Rect(440, 350, 80, 80)
chip5_rect = pygame.Rect(560, 350, 80, 80)
chip25_rect = pygame.Rect(680, 350, 80, 80)
chip100_rect = pygame.Rect(800, 350, 80, 80)

clear_bet_rect = pygame.Rect(450, 450, 120, 50)
deal_bet_rect = pygame.Rect(600, 450, 120, 50)
all_in_rect = pygame.Rect(750, 450, 120, 50)
# -----------------------------
hit_text = font.render("Hit", True, (255,255,255))
stand_text = font.render("Stand", True, (255,255,255))
double_text = font.render("Double", True, (255,255,255))

play_again_text = font.render("Play Again", True, (255,255,255))

insurance_yes_text = font.render("Yes", True, (255,255,255))
insurance_no_text = font.render("No", True, (255,255,255))

chip1_text = chip_font.render("$1", True, (255,255,255))
chip5_text = chip_font.render("$5", True, (255,255,255))
chip25_text = chip_font.render("$25", True, (255,255,255))
chip100_text = chip_font.render("$100", True, (255,255,255))

all_in_text = font.render("All In", True, (255,255,255))

# -----------------------------
# HANDS / DECK
# -----------------------------
deck = []
set_cut_card()

player_hand = []
dealer_hand = []

# -----------------------------
# HELPERS
# -----------------------------
def card_key(card):
    r, s = card
    return f"{r}_of_{s}"

def draw_panel(text, pos, color=(0,0,0), alpha=180, text_color=(255,255,255), f=font, draw=True):
    surf = f.render(text, True, text_color)
    w, h = surf.get_size()

    box = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
    box.fill((*color, alpha))

    if draw:
        screen.blit(box, pos)
        screen.blit(surf, (pos[0] + 10, pos[1] + 10))

    return w + 20, h + 20

def center_pos(width, height):
    return (WIDTH // 2 - width // 2, HEIGHT // 2 - height // 2)

def draw_button(rect, color, text):
    pygame.draw.rect(screen, color, rect)

    text_rect = text.get_rect(center=rect.center)
    screen.blit(text, text_rect)

def draw_chip(rect, color, text_surface):
    pygame.draw.circle(screen, color, rect.center, rect.width // 2)
    pygame.draw.circle(screen, (255,255,255), rect.center, rect.width // 2, 3)

    screen.blit(text_surface, text_surface.get_rect(center=rect.center))

def draw_hand(hand, x, y, hide_second=False, diagonal=False):
    for i, card in enumerate(hand):

        if diagonal:
            draw_x = x + i * 40
            draw_y = y - i * 20
        else:
            draw_x = x + i * 40
            draw_y = y

        if hide_second and i == 1:
            screen.blit(card_back, (draw_x, draw_y))
        else:
            screen.blit(card_images[card_key(card)], (draw_x, draw_y))

def calculate_hand_total(hand):
    total = 0
    aces = 0

    for r, s in hand:
        total += card_values[r]
        if r == "Ace":
            aces += 1

    while total > 21 and aces:
        total -= 10
        aces -= 1

    return total

def is_soft(hand):
    total = sum(card_values[r] for r, s in hand)
    aces = sum(1 for r, s in hand if r == "Ace")
    return aces > 0 and total <= 21

def dealer_has_blackjack():
    a, b = dealer_hand[0][0], dealer_hand[1][0]
    return (
        (a == "Ace" and b in ["10","Jack","Queen","King"]) or
        (b == "Ace" and a in ["10","Jack","Queen","King"])
    )

# -----------------------------
# ROUND END
# -----------------------------
def end_round(message):
    global game_over, show_dealer, end_message, player_locked, bankrupt

    show_dealer = True
    game_over = True
    player_locked = True
    end_message = message

    if chips <= 0: 
        bankrupt = True

# -----------------------------
# RENDER
# -----------------------------
def render():
    screen.blit(table_img, (0, 0))

    draw_hand(dealer_hand, 603, 15, hide_second=not show_dealer)
    draw_hand(player_hand, 603, 505, diagonal=True)

    draw_panel(f"Player: {calculate_hand_total(player_hand)}", (590, 665))

    if len(dealer_hand) > 0:
        dealer_val = calculate_hand_total(dealer_hand) if show_dealer else card_values[dealer_hand[0][0]]
    else:
        dealer_val = 0    
    
    draw_panel(f"Dealer: {dealer_val}", (590, 205))

    draw_panel(f"Chips: {chips}", (25, 20))
    draw_panel(f"Bet: {bet}", (25, 60))

    if not game_over and not insurance_screen:
        draw_button(hit_rect, (200,0,0), hit_text)
        draw_button(stand_rect, (0,0,200), stand_text)

        # ===== ADDED DOUBLE BUTTON RENDER =====
        if len(player_hand) == 2:
            draw_button(double_rect, (200,150,0), double_text)

    elif game_over:
        size = draw_panel(end_message, (0, 0), color=(0,0,0), alpha=200, text_color=(255,255,0), f=big_font, draw=False)
        pos = center_pos(*size)
        draw_panel(end_message, pos, color=(0,0,0), alpha=200, text_color=(255,255,0), f=big_font)
        pygame.draw.rect(screen, (0,150,0), play_again_rect)
        screen.blit(play_again_text, (play_again_rect.x + 20, play_again_rect.y + 15))

    if insurance_screen:
        draw_panel("INSURANCE? Dealer shows Ace",(420, 250),text_color=(255,255,0),f=big_font)
        draw_button(insurance_yes_rect, (0,150,0), insurance_yes_text)
        draw_button(insurance_no_rect, (150,0,0), insurance_no_text)
    pygame.display.flip()

    if insurance_error:
        draw_panel(insurance_error, (400, 250), text_color=(255,0,0))

# -----------------------------
# DEAL
# -----------------------------
def deal(hand):
    card = random.choice(deck)
    deck.remove(card)
    hand.append(card)
    check_cut_card()

    render()
    pygame.time.delay(DEAL_DELAY)

# -----------------------------
# DOUBLE DOWN
# -----------------------------
def double_down():
    global chips, bet, player_locked

    if player_locked:
        return

    if len(player_hand) != 2:
        return

    if chips < bet:
        return

    player_locked = True

    chips -= bet
    bet *= 2

    deal(player_hand)

    if calculate_hand_total(player_hand) > 21:
        end_round("You Bust! Dealer Wins")
    else:
        dealer_play()

def resume_after_insurance():
    global chips

    p_total = calculate_hand_total(player_hand)

    if dealer_has_blackjack():
        if p_total == 21 and insurance_hit == True:
            chips += bet
            end_round("Insurance hits, hand pushes") 
    
        elif p_total == 21:
            chips += bet
            end_round("Push")
        else:
            end_round("Dealer Blackjack!")
        return

    # normal blackjack check after insurance
    if p_total == 21:
        winnings = (bet * 3) // 2
        chips += winnings
        end_round(f"Blackjack! You won {winnings} chips!")

# -----------------------------
# RESET ROUND
# -----------------------------
def reset_round():
    global player_hand, dealer_hand, game_over, show_dealer, player_locked
    global insurance_screen, insurance_bet

    player_hand = []
    dealer_hand = []
    game_over = False
    show_dealer = False
    player_locked = False
    insurance_screen = False
    insurance_bet = 0 
    insurance_error = ""

    if cut_triggered:
        reshuffle_deck()

# -----------------------------
# START ROUND
# -----------------------------
def start_round():
    global chips, bet, insurance_screen

    reset_round()

    deal(player_hand)
    deal(dealer_hand)
    deal(player_hand)
    deal(dealer_hand)

    if dealer_hand[0][0] == "Ace":
        max_insurance = bet // 2
        if chips >= max_insurance:
            insurance_screen = True
            return
        insurance_screen = False





    # -----------------------------
    # HAND VALUES
    # -----------------------------
    p_total = calculate_hand_total(player_hand)

    p_blackjack = (p_total == 21 and len(player_hand) == 2)
    d_blackjack = dealer_has_blackjack()

    # -----------------------------
    # RESOLVE MAIN HAND
    # -----------------------------

    if insurance_screen:
        return
    
    if p_blackjack or d_blackjack:
        if p_blackjack and d_blackjack:
            # PUSH (important: NO blackjack payout)
            chips += bet
            result = "Push"
        elif p_blackjack:
            winnings = (bet * 3) // 2
            chips += bet + winnings
            result = f"Blackjack! You won {winnings} chips!"
        else:
            result = "Dealer Blackjack!"
        end_round(result)
# -----------------------------
# DEALER LOGIC
# -----------------------------
def dealer_play():
    global chips, show_dealer

    show_dealer = True

    player_total = calculate_hand_total(player_hand)

    if player_total > 21:
        end_round("You Bust! Dealer Wins")
        return

    render()
    pygame.time.delay(DEAL_DELAY)

    while True:
        total = calculate_hand_total(dealer_hand)

        if total < 17 or (total == 17 and is_soft(dealer_hand)):
            deal(dealer_hand)
        else:
            break

    dealer_total = calculate_hand_total(dealer_hand)

    if dealer_total > 21:
        winnings = bet * 2
        chips += winnings
        result = f"Dealer busts! You won {winnings} chips!"
    elif player_total > dealer_total:
        winnings = bet * 2
        chips += winnings
        result = f"You won {winnings} chips!"
    elif player_total < dealer_total:
        result = "Dealer Wins"
    else:
        result = "Push"
        chips += bet

    end_round(result)

# -----------------------------
# INITIALIZE DECK
# -----------------------------
deck = [(r, s) for s in suits for r in ranks] * 6
random.shuffle(deck)
set_cut_card()

# -----------------------------
# MAIN LOOP
# -----------------------------
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif bet_screen:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                if chip1_rect.collidepoint(mx, my):
                    if chips >= 1:
                        bet += 1
                        chips -= 1
                elif chip5_rect.collidepoint(mx, my):
                    if chips >= 5:
                        bet += 5
                        chips -= 5
                elif chip25_rect.collidepoint(mx, my):
                    if chips >= 25:
                        bet += 25
                        chips -= 25
                elif chip100_rect.collidepoint(mx, my):
                    if chips >= 100:
                        bet += 100
                        chips -= 100
                elif all_in_rect.collidepoint(mx, my):
                    if chips > 0:
                        bet += chips
                        chips = 0
                elif clear_bet_rect.collidepoint(mx, my):
                    chips += bet
                    bet = 0
                elif deal_bet_rect.collidepoint(mx, my):
                    if bet > 0:
                        bet_screen = False
                        start_round()

        else:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                if insurance_screen:

                    if insurance_yes_rect.collidepoint(mx, my):
                        insurance_bet = bet // 2
                        chips -= insurance_bet
                        if dealer_has_blackjack():
                            chips += (insurance_bet * 3)
                            insurance_screen = False
                            insurance_hit = True
                        else:
                            insurance_screen = False

                        resume_after_insurance()

                    elif insurance_no_rect.collidepoint(mx, my):
                        insurance_bet = 0
                        insurance_screen = False
                        resume_after_insurance()

                    continue

                if game_over:
                    if play_again_rect.collidepoint(mx, my):
                        bet_screen = True
                        bet = 0

                else:
                    if hit_rect.collidepoint(mx, my):
                        if player_locked:
                            continue
                        deal(player_hand)

                        total = calculate_hand_total(player_hand)

                        if total > 21:
                            end_round("You Bust! Dealer Wins")
                        elif total == 21:
                            player_locked = True
                            dealer_play()

                    elif stand_rect.collidepoint(mx, my):
                        if player_locked:
                            continue

                        dealer_play()

                    elif double_rect.collidepoint(mx, my):
                        if len(player_hand) == 2 and not game_over and not player_locked:
                            double_down()

    if bet_screen:
        screen.blit(table_img, (0, 0))

        if bankrupt:
            title_w, title_h = font.render("OUT OF CHIPS", True, (255,0,0)).get_size()
            sub_w, sub_h = font.render("Restart game to play again", True, (255,255,255)).get_size()

            block_width = max(title_w, sub_w) + 20
            block_height = (title_h + sub_h) + 30

            x, y = center_pos(block_width, block_height)

            draw_panel("OUT OF CHIPS", (x, y), text_color=(255,0,0), f=big_font)
            draw_panel("Restart game to play again", (x, y + 70))

        else: 
            draw_panel("Place Your Bet", (500, 200), f=big_font)
            draw_panel(f"Bet: {bet}", (615, 260))
            draw_panel(f"Chips: {chips}", (25, 20))

            draw_chip(chip1_rect, (220,220,220), chip1_text)
            draw_chip(chip5_rect, (200,0,0), chip5_text)
            draw_chip(chip25_rect, (0,150,0), chip25_text)
            draw_chip(chip100_rect, (0,0,0), chip100_text)
            draw_button(all_in_rect, (180,0,0), all_in_text)

            draw_button(clear_bet_rect, (120,120,120), font.render("Clear", True, (255,255,255)))
            draw_button(deal_bet_rect, (0,120,220), font.render("Deal", True, (255,255,255)))

        pygame.display.flip()

    else:
        render()

pygame.quit()