import random
import sys

# ── Card / Deck ──────────────────────────────────────────────────────────────

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]


def card_value(rank: str) -> int:
    if rank in ("J", "Q", "K"):
        return 10
    if rank == "A":
        return 11
    return int(rank)

class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit
        self.value = card_value(self.rank)

    def format_card(self):
        return f"[{self.rank}{self.suit}]"

class Hand:
    def __init(self, total, cards):
        self.total = 0
        self.cards = []

    def add_card(self, card):
        self.cards.append(card)

    def total(self):
        self.total = sum(card.value for card, _ in self.cards)
        aces = sum(1 for card in self.cards if card.rank == "A")
        while self.total > 21 and aces:
            self.total -= 10
            aces -= 1
        return self.total
    
    def format_hand(self, hide_second):
        if hide_second and len(self.cards) >= 2:
            return f"{(self.cards[0].format_card())} [??]"
        return "  ".join(c.format_card() for c in self.cards)

def make_deck() -> list[Card]:
    deck = [Card(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck


# ── Display ───────────────────────────────────────────────────────────────────

def divider():
    print("─" * 48)


def show_table(dealer: Hand, player: Hand, hide_dealer: bool = True):
    divider()
    if hide_dealer:
        print(f"  Dealer: {dealer.format_hand(hide_second=True)}")
    else:
        print(f"  Dealer: {dealer.format_hand(hide_second=False)}  (total: {dealer.total()})")
    print()
    print(f"  You:    {player.format_hand(hide_second=False)}  (total: {player.total()})")
    divider()


# ── Game logic ────────────────────────────────────────────────────────────────

def deal_hand(player:Hand, dealer: Hand, deck: list):
    player.add_card(deck.pop())
    player.add_card(deck.pop())
    dealer.add_card(deck.pop())
    dealer.add_card(deck.pop())

def player_turn(deck: list, player: Hand, dealer: Hand) -> bool:
    """Returns False if player busts."""
    while True:
        show_table(dealer, player, hide_dealer=True)
        total = player.total
        if total == 21:
            print("  ✨ Blackjack! You hit 21!")
            return True
        if total > 21:
            return False

        choice = input("  (h)it  (s)tand  (q)uit  > ").strip().lower()
        if choice in ("h", "hit"):
            card = deck.pop()
            player.add_card(card)
            print(f"\n  You drew {card.format_card()}")
        elif choice in ("s", "stand"):
            return True
        elif choice in ("q", "quit"):
            print("\n  Thanks for playing. Goodbye!\n")
            sys.exit()
        else:
            print("  Please enter h, s, or q.")


def dealer_turn(deck: list, dealer: Hand):
    """Dealer hits on soft 16 or below, stands on 17+."""
    while dealer.total < 17:
        dealer.add_card(deck.pop())


def determine_result(player: Hand, dealer: Hand):
    p, d = player.total, dealer.total
    if p > 21:
        return "bust"
    if d > 21:
        return "dealer_bust"
    if p > d:
        return "win"
    if p < d:
        return "lose"
    return "push"

RESULT_MESSAGES = {
    "bust":        ("You busted!",                  "lose"),
    "dealer_bust": ("Dealer busted — you win!",      "win"),
    "win":         ("You win!",                      "win"),
    "lose":        ("Dealer wins.",                  "lose"),
    "push":        ("Push — it's a tie!",            "push"),
}

def play_round(deck: list, chips: int):
    print(f"\n  Chips: {chips}")
    while True:
        try:
            bet = int(input(f"  Bet how many chips? (1–{chips}) > "))
            if 1 <= bet <= chips:
                break
            print(f"  Please enter a number between 1 and {chips}.")
        except ValueError:
            print("  Please enter a whole number.")

    player = Hand()
    dealer = Hand()

    deal_hand(player, dealer, deck)
    print()

    # Check for natural blackjack
    player_bj = player.total == 21
    dealer_bj = dealer.total == 21

    if player_bj or dealer_bj:
        show_table(dealer, player, hide_dealer=False)
        if player_bj and dealer_bj:
            print("Both have Blackjack — Push!")
            return chips
        if player_bj:
            winnings = int(bet * 1.5)
            print(f"Blackjack! You win {winnings} chips!")
            return chips + winnings
        print("Dealer has Blackjack. You lose.")
        return chips - bet

    # Player's turn
    player_ok = player_turn(deck, player, dealer)

    # Dealer's turn (only if player didn't bust)
    if player_ok:
        dealer_turn(deck, dealer)

    show_table(dealer, player, hide_dealer=False)

    result = determine_result(player, dealer)
    message, outcome = RESULT_MESSAGES[result]
    print(f"\n  {message}")

    if outcome == "win":
        print(f"  +{bet} chips")
        return chips + bet
    if outcome == "lose":
        print(f"  -{bet} chips")
        return chips - bet
    return chips  # push


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print()
    print("  ╔══════════════════════════════════════════╗")
    print("  ║          ♠  BLACKJACK  ♥                ║")
    print("  ║      Beat the dealer — aim for 21       ║")
    print("  ╚══════════════════════════════════════════╝")

    chips = 100
    deck = make_deck()

    while True:
        # Reshuffle when the deck runs low
        if len(deck) < 15:
            print("\n  🔀 Reshuffling deck...")
            deck = make_deck()

        chips = play_round(deck, chips)

        if chips <= 0:
            print("\n  You're out of chips. Game over!\n")
            break

        print(f"\n  Chips remaining: {chips}")
        again = input("  Play another round? (y/n) > ").strip().lower()
        if again not in ("y", "yes"):
            print(f"\n  You walk away with {chips} chips. Thanks for playing!\n")
            break


if __name__ == "__main__":
    main()