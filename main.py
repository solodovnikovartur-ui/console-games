import random

MOBS = {
    "1": {"name": "слизень", "hp": 30, "damage": 5, "type": "simple", "reward": "heal_amulet"},
    "2": {"name": "красный слизень", "hp": 45, "damage": 10, "type": "simple"},
    "3": {
        "name": "волк",
        "hp": 60,
        "damage": 20,
        "type": "tactical",
        "defend_block": 5,
        "defend_attack": 0,
    },
}

MOBS_TIER2 = {
    "1": {
        "name": "голем",
        "hp": 75,
        "damage": 25,
        "type": "tactical",
        "defend_block": 15,
        "defend_attack": 5,
        "reward": "attack_amulet",
    },
    "2": {
        "name": "альфа волк",
        "hp": 90,
        "damage": 30,
        "type": "tactical",
        "defend_block": 15,
        "defend_attack": 10,
    },
}

MOBS_TIER3 = {
    "1": {
        "name": "кролик",
        "hp": 90,
        "damage": 30,
        "type": "tactical",
        "defend_block": 15,
        "defend_attack": 10,
        "dodge_chance": 0.33,
    },
    "2": {
        "name": "еж",
        "hp": 90,
        "damage": 30,
        "type": "tactical",
        "defend_block": 15,
        "defend_attack": 10,
        "reflect_chance": 0.5,
    },
    "3": {
        "name": "тяжёлый кролик",
        "hp": 110,
        "damage": 35,
        "type": "tactical",
        "defend_block": 20,
        "defend_attack": 15,
    },
}

BOSS = {
    "name": "босс",
    "hp": 150,
    "damage": 40,
    "type": "tactical",
    "defend_attack": 100,
    "no_defend": True,
    "counter_chance": 0.05,
}

BONUSES = {
    "full_heal": {
        "name": "Полное лечение",
        "description": "HP на максимум, максимум HP +50",
    },
    "damage_5": {
        "name": "+5 урона",
        "description": "Атака и защита наносят на 5 больше урона",
    },
    "defense_10": {
        "name": "+10 защиты",
        "description": "При любом действии блокируешь на 10 больше урона",
    },
    "icicle": {
        "name": "Сосулька",
        "description": "Лечишься на урон, который нанёс мобу",
    },
    "red_eye": {
        "name": "Красный глаз",
        "description": "33% шанс увернуться от атаки моба",
    },
}

PLAYER_HP_START = 100
PLAYER_HP_MAX = 150
PLAYER_ATTACK = 15
DEFEND_BLOCK = 20
DEFEND_DAMAGE = 5
AMULET_DEFEND_BLOCK = 10
AMULET_HEAL = 10
AMULET_PASSIVE_HEAL = 5
ATTACK_AMULET_BONUS = 5
BONUS_DAMAGE = 5
BONUS_DEFENSE = 10
BONUS_FULL_HEAL_EXTRA_MAX = 50
RED_EYE_CHANCE = 0.33
LEVEL_STAT_BONUS = 5
XP_HIT_MOB = 3
XP_KILL_MOB = 5
XP_MOB_HIT_PLAYER = 1


def create_player():
    return {
        "hp": PLAYER_HP_START,
        "hp_max": PLAYER_HP_MAX,
        "has_heal_amulet": False,
        "has_attack_amulet": False,
        "bonuses": [],
        "level": 1,
        "xp": 0,
    }


def has_bonus(player, bonus_id):
    return bonus_id in player["bonuses"]


def get_level_stat_bonus(player):
    return (player["level"] - 1) * LEVEL_STAT_BONUS


def xp_to_next_level(level):
    return level * 10


def add_xp(player, amount):
    if amount <= 0:
        return
    player["xp"] += amount
    needed = xp_to_next_level(player["level"])
    print(f"+{amount} опыта ({player['xp']}/{needed})")
    while player["xp"] >= xp_to_next_level(player["level"]):
        player["xp"] -= xp_to_next_level(player["level"])
        player["level"] += 1
        print(
            f"Новый уровень {player['level']}! "
            f"Урон атаки и защиты +{LEVEL_STAT_BONUS}, "
            f"блок защиты и лечения +{LEVEL_STAT_BONUS}, "
            f"лечение +{LEVEL_STAT_BONUS}."
        )


def get_player_attack(player):
    bonus = ATTACK_AMULET_BONUS if player["has_attack_amulet"] else 0
    return PLAYER_ATTACK + bonus + get_level_stat_bonus(player)


def get_defend_damage(player):
    bonus = ATTACK_AMULET_BONUS if player["has_attack_amulet"] else 0
    return DEFEND_DAMAGE + bonus + get_level_stat_bonus(player)


def get_heal_amount(player):
    return AMULET_HEAL + get_level_stat_bonus(player)


def get_outgoing_damage(choice, player):
    if choice == "2":
        damage = get_player_attack(player)
    elif choice == "1":
        damage = get_defend_damage(player)
    else:
        return 0
    if has_bonus(player, "damage_5"):
        damage += BONUS_DAMAGE
    return damage


def get_incoming_block(choice, player):
    level_bonus = get_level_stat_bonus(player)
    if choice == "1":
        block = DEFEND_BLOCK + level_bonus
    elif choice == "2":
        block = 0
    else:
        block = AMULET_DEFEND_BLOCK + level_bonus
    if has_bonus(player, "defense_10"):
        block += BONUS_DEFENSE
    return block


def heal_player(player_hp, amount, hp_max):
    return min(hp_max, player_hp + amount)


def ask_action(has_heal_amulet):
    if has_heal_amulet:
        print("Будем защищаться, атаковать или лечиться?")
        valid = ("1", "2", "3")
        prompt = "1, 2 или 3? "
        hint = "Введи 1 (защита), 2 (атака) или 3 (лечение амулетом)."
    else:
        print("Будем защищаться или атаковать?")
        valid = ("1", "2")
        prompt = "1 или 2? "
        hint = "Введи 1 (защита) или 2 (атака)."

    while True:
        choice = input(prompt).strip()
        if choice in valid:
            return choice
        print(hint)


def choose_mob(available, mobs):
    print("Кого будем бить?")
    for key in sorted(available):
        print(f"{key} — {mobs[key]['name']}")
    keys = ", ".join(sorted(available))
    while True:
        choice = input(f"Выбери {keys}: ").strip()
        if choice in available:
            return choice
        print("Выбери моба из списка.")


def choose_bonus(player):
    taken = set(player["bonuses"])
    available = [bonus_id for bonus_id in BONUSES if bonus_id not in taken]
    offered_ids = random.sample(available, min(2, len(available)))

    print("Выбери бонус!")
    for index, bonus_id in enumerate(offered_ids, start=1):
        bonus = BONUSES[bonus_id]
        print(f"{index} — {bonus['name']}: {bonus['description']}")

    valid = tuple(str(i) for i in range(1, len(offered_ids) + 1))
    prompt = " или ".join(valid) + "? "
    while True:
        choice = input(prompt).strip()
        if choice in valid:
            selected_id = offered_ids[int(choice) - 1]
            break
        print(f"Введи {' или '.join(valid)}.")

    player["bonuses"].append(selected_id)
    print(f"Ты получил: {BONUSES[selected_id]['name']}!")
    if selected_id == "full_heal":
        player["hp_max"] += BONUS_FULL_HEAL_EXTRA_MAX
        player["hp"] = player["hp_max"]
        print(f"HP восстановлено! Новый максимум: {player['hp_max']}.")
    return player


def apply_passive_heal(player):
    if player["has_heal_amulet"]:
        player["hp"] = heal_player(player["hp"], AMULET_PASSIVE_HEAL, player["hp_max"])
        print(f"Амулет лечит на {AMULET_PASSIVE_HEAL} HP.")


def apply_icicle_heal(player, damage_dealt):
    if not has_bonus(player, "icicle") or damage_dealt <= 0:
        return
    old_hp = player["hp"]
    player["hp"] = heal_player(player["hp"], damage_dealt, player["hp_max"])
    healed = player["hp"] - old_hp
    if healed > 0:
        print(f"Сосулька: +{healed} HP за нанесённый урон.")


def apply_incoming_damage(player, incoming, choice, mob_name=None, is_counter=False, grant_hit_xp=True):
    name = mob_name.capitalize() if mob_name else "Моб"

    if has_bonus(player, "red_eye") and random.random() < RED_EYE_CHANCE:
        print("Красный глаз: ты увернулся!")
        return player["hp"]

    block = get_incoming_block(choice, player)
    damage = max(0, incoming - block)
    blocked = incoming - damage

    if is_counter:
        if damage == 0:
            print(
                f"{name} защищается и контратакует на {incoming}, "
                f"но защита блокирует весь урон."
            )
        else:
            print(
                f"{name} защищается и контратакует на {incoming}, "
                f"защита блокирует {blocked}, ты получаешь {damage} урона."
            )
    elif choice == "2":
        print(f"{name} атакует и наносит {damage} урона!")
    elif damage == 0:
        print(f"{name} атакует на {incoming}, защита блокирует весь урон.")
    else:
        print(
            f"{name} атакует на {incoming}, защита блокирует {blocked}, "
            f"ты получаешь {damage} урона."
        )

    player["hp"] -= damage
    if grant_hit_xp and damage > 0:
        add_xp(player, XP_MOB_HIT_PLAYER)
    return player["hp"]


def apply_reflect_damage(player, incoming, choice, mob_name):
    print(f"{mob_name.capitalize()} отразил {incoming} урона!")
    return apply_incoming_damage(player, incoming, choice, mob_name=mob_name)


def grant_hit_xp(player, damage_dealt):
    if damage_dealt > 0:
        add_xp(player, XP_HIT_MOB)


def print_player_status(player, mob_name, mob_hp):
    needed = xp_to_next_level(player["level"])
    print(
        f"Твоё HP: {player['hp']}, уровень: {player['level']}, "
        f"опыт: {player['xp']}/{needed}, HP {mob_name}: {mob_hp}"
    )


def apply_reward(mob, player):
    reward = mob.get("reward")
    if reward == "heal_amulet" and not player["has_heal_amulet"]:
        player["has_heal_amulet"] = True
        print("Ты получил амулет! Теперь доступно лечение (3).")
    if reward == "attack_amulet" and not player["has_attack_amulet"]:
        player["has_attack_amulet"] = True
        print("Ты получил амулет атаки! Урон атаки и защиты +5.")


def fight_simple_mob(player, mob):
    mob_hp = mob["hp"]
    mob_damage = mob["damage"]
    mob_name = mob["name"]

    print(f"Появился {mob_name}! (HP: {mob_hp})")
    print(
        f"Твоё HP: {player['hp']}, уровень: {player['level']}, "
        f"опыт: {player['xp']}/{xp_to_next_level(player['level'])}"
    )

    while player["hp"] > 0 and mob_hp > 0:
        choice = ask_action(player["has_heal_amulet"])
        damage_dealt_to_mob = 0

        if choice == "2":
            damage = get_outgoing_damage("2", player)
            mob_hp -= damage
            damage_dealt_to_mob = damage
            grant_hit_xp(player, damage_dealt_to_mob)
            print(f"Ты атакуешь {mob_name} и наносишь {damage} урона!")
            apply_incoming_damage(player, mob_damage, choice, mob_name=mob_name)

        elif choice == "1":
            damage = get_outgoing_damage("1", player)
            mob_hp -= damage
            damage_dealt_to_mob = damage
            grant_hit_xp(player, damage_dealt_to_mob)
            print(f"Ты защищаешься и наносишь {damage} урона!")
            apply_incoming_damage(player, mob_damage, choice, mob_name=mob_name)

        else:
            heal_amount = get_heal_amount(player)
            player["hp"] = heal_player(player["hp"], heal_amount, player["hp_max"])
            block = get_incoming_block("3", player)
            print(f"Ты лечишься на {heal_amount} HP и защищаешься на {block}!")
            apply_incoming_damage(player, mob_damage, choice, mob_name=mob_name)

        apply_icicle_heal(player, damage_dealt_to_mob)
        apply_passive_heal(player)

        if mob_hp <= 0:
            add_xp(player, XP_KILL_MOB)
            print(f"{mob_name.capitalize()} повержен!")
        else:
            print_player_status(player, mob_name, mob_hp)

    return player["hp"]


def pick_mob_action(mob):
    if mob.get("no_defend"):
        return "attack"
    return random.choice(("defend", "attack"))


def fight_tactical_mob(player, mob):
    mob_hp = mob["hp"]
    mob_damage = mob["damage"]
    mob_name = mob["name"]
    defend_block = mob.get("defend_block", 0)
    defend_attack = mob.get("defend_attack", 0)

    print(f"Появился {mob_name}! (HP: {mob_hp})")
    print(
        f"Твоё HP: {player['hp']}, уровень: {player['level']}, "
        f"опыт: {player['xp']}/{xp_to_next_level(player['level'])}"
    )

    while player["hp"] > 0 and mob_hp > 0:
        choice = ask_action(player["has_heal_amulet"])
        mob_action = pick_mob_action(mob)
        damage_dealt_to_mob = 0

        if choice == "2":
            damage = get_outgoing_damage("2", player)
            print(f"Ты атакуешь {mob_name}!")
        elif choice == "1":
            damage = get_outgoing_damage("1", player)
            print(f"Ты защищаешься и наносишь {damage} урона!")
        else:
            damage = 0
            heal_amount = get_heal_amount(player)
            player["hp"] = heal_player(player["hp"], heal_amount, player["hp_max"])
            block = get_incoming_block("3", player)
            print(f"Ты лечишься на {heal_amount} HP и защищаешься на {block}!")

        if choice in ("1", "2"):
            if mob_action == "defend" and defend_block > 0:
                damage = max(0, damage - defend_block)
                print(f"{mob_name.capitalize()} блокирует {defend_block} урона!")

            dodge_chance = mob.get("dodge_chance", 0)
            if damage > 0 and dodge_chance > 0 and random.random() < dodge_chance:
                print(f"{mob_name.capitalize()} увернулся! Урон не прошёл.")
                damage = 0

            damage_dealt_to_mob = damage
            mob_hp -= damage
            grant_hit_xp(player, damage_dealt_to_mob)
            if choice == "2":
                print(f"Ты наносишь {damage} урона!")

            reflect_chance = mob.get("reflect_chance", 0)
            if choice == "2" and damage_dealt_to_mob > 0 and reflect_chance > 0:
                if random.random() < reflect_chance:
                    apply_reflect_damage(player, damage_dealt_to_mob, choice, mob_name)

        if mob_action == "attack":
            incoming = mob_damage
            if mob.get("no_defend") and defend_attack > 0:
                if random.random() < mob.get("counter_chance", 0):
                    incoming = defend_attack
                    print(f"{mob_name.capitalize()} наносит сокрушительный удар на {incoming}!")
                else:
                    print(f"{mob_name.capitalize()} атакует!")
            else:
                print(f"{mob_name.capitalize()} атакует!")
            apply_incoming_damage(player, incoming, choice, mob_name=mob_name)
        elif mob_action == "defend":
            print(f"{mob_name.capitalize()} защищается!")
            if defend_attack > 0:
                apply_incoming_damage(
                    player, defend_attack, choice, mob_name=mob_name, is_counter=True
                )

        apply_icicle_heal(player, damage_dealt_to_mob)
        apply_passive_heal(player)

        if mob_hp <= 0:
            add_xp(player, XP_KILL_MOB)
            print(f"{mob_name.capitalize()} повержен!")
        else:
            print_player_status(player, mob_name, mob_hp)

    return player["hp"]


def fight_mob(player, mob):
    if mob["type"] == "simple":
        return fight_simple_mob(player, mob)
    return fight_tactical_mob(player, mob)


def run_mob_phase(player, mobs):
    available = set(mobs.keys())

    while available:
        mob_key = choose_mob(available, mobs)
        mob = mobs[mob_key]
        player["hp"] = fight_mob(player, mob)

        if player["hp"] <= 0:
            return player, False

        apply_reward(mob, player)
        available.remove(mob_key)

        if available:
            print("Выбери следующего моба:")

    return player, True


def play_game():
    player = create_player()

    player, won = run_mob_phase(player, MOBS)
    if not won:
        print("Ты проиграл...")
        return

    print("Победа! Все мобы первого уровня повержены!")
    print("Открывается новый список мобов!")

    player, won = run_mob_phase(player, MOBS_TIER2)
    if not won:
        print("Ты проиграл...")
        return

    print("Победа! Все мобы второго уровня повержены!")
    player = choose_bonus(player)

    print("Открывается третий уровень мобов!")
    player, won = run_mob_phase(player, MOBS_TIER3)
    if not won:
        print("Ты проиграл...")
        return

    print("Победа! Все мобы третьего уровня повержены!")
    player = choose_bonus(player)

    print("Появился босс!")
    player["hp"] = fight_mob(player, BOSS)
    if player["hp"] <= 0:
        print("Ты проиграл...")
        return

    print("Победа! Босс повержен! Ты прошёл игру!")
    print(f"Финальный уровень: {player['level']}")


RULETTA_REWARDS = {1: 300, 2: 600, 3: 1200}
RULETTA_GOAL = 1_000_000
RULETTA_UPGRADE1_BASE_COST = 300
RULETTA_UPGRADE1_COST_STEP = 100
RULETTA_UPGRADE1_BONUS = 10
RULETTA_UPGRADE2_BASE_COST = 300
RULETTA_UPGRADE2_COST_STEP = 100
RULETTA_UPGRADE2_BONUS = 0.01
RULETTA_UPGRADE3_BASE_COST = 3000
RULETTA_UPGRADE3_COST_STEP = 1000
RULETTA_UPGRADE3_BONUS = 0.10
RULETTA_UPGRADE5_UNLOCK = 5
RULETTA_UPGRADE5_BASE_COST = 300
RULETTA_UPGRADE5_COST_STEP = 100
RULETTA_UPGRADE5_BONUS = 100
RULETTA_UPGRADE6_UNLOCK = 5
RULETTA_UPGRADE6_BASE_COST = 300
RULETTA_UPGRADE6_COST_STEP = 200
RULETTA_UPGRADE6_BONUS_2 = 0.50
RULETTA_UPGRADE6_BONUS_3 = 1.00


def create_ruletka_state():
    return {
        "points": 0,
        "upgrade1": 0,
        "upgrade2": 0,
        "upgrade3": 0,
        "upgrade5": 0,
        "upgrade6": 0,
    }


def get_upgrade1_cost(state):
    return RULETTA_UPGRADE1_BASE_COST + state["upgrade1"] * RULETTA_UPGRADE1_COST_STEP


def get_upgrade2_cost(state):
    return RULETTA_UPGRADE2_BASE_COST + state["upgrade2"] * RULETTA_UPGRADE2_COST_STEP


def get_upgrade3_cost(state):
    return RULETTA_UPGRADE3_BASE_COST + state["upgrade3"] * RULETTA_UPGRADE3_COST_STEP


def is_upgrade5_unlocked(state):
    return state["upgrade1"] >= RULETTA_UPGRADE5_UNLOCK


def get_upgrade5_cost(state):
    return RULETTA_UPGRADE5_BASE_COST + state["upgrade5"] * RULETTA_UPGRADE5_COST_STEP


def is_upgrade6_unlocked(state):
    return state["upgrade2"] >= RULETTA_UPGRADE6_UNLOCK


def get_upgrade6_cost(state):
    return RULETTA_UPGRADE6_BASE_COST + state["upgrade6"] * RULETTA_UPGRADE6_COST_STEP


def buy_upgrade(state, upgrade_key, cost):
    if state["points"] < cost:
        print("Не хватает очков!")
        return False
    state["points"] -= cost
    state[upgrade_key] += 1
    print("Улучшение куплено!")
    if upgrade_key == "upgrade1" and state["upgrade1"] == RULETTA_UPGRADE5_UNLOCK:
        print("Открыто новое улучшение 5 — пассивный доход после каждой игры!")
    if upgrade_key == "upgrade2" and state["upgrade2"] == RULETTA_UPGRADE6_UNLOCK:
        print("Открыто новое улучшение 6 — бонус за 2 и 3 угадывания!")
    return True


def calculate_ruletka_reward(correct, state):
    base = RULETTA_REWARDS.get(correct, 0)
    if base == 0:
        return 0
    bonus_per_guess = state["upgrade1"] * RULETTA_UPGRADE1_BONUS
    total = base + bonus_per_guess * correct
    multiplier = 1 + state["upgrade3"] * RULETTA_UPGRADE3_BONUS
    if state["upgrade6"] > 0:
        if correct == 2:
            multiplier += state["upgrade6"] * RULETTA_UPGRADE6_BONUS_2
        elif correct == 3:
            multiplier += state["upgrade6"] * RULETTA_UPGRADE6_BONUS_3
    return int(total * multiplier)


def play_ruletka_round(state):
    print("Рулетка! Угадай число 1, 2 или 3. У тебя 3 попытки.")
    correct = 0
    luck_bonus = state["upgrade2"] * RULETTA_UPGRADE2_BONUS

    for attempt in range(1, 4):
        secret = random.randint(1, 3)
        while True:
            guess = input(f"Попытка {attempt}/3 — 1, 2 или 3? ").strip()
            if guess in ("1", "2", "3"):
                break
            print("Введи 1, 2 или 3.")

        guess_num = int(guess)
        if guess_num == secret:
            correct += 1
            print("Верно!")
        elif random.random() < luck_bonus:
            correct += 1
            print(f"Мимо! Выпало {secret}, но удача спасла!")
        else:
            print(f"Мимо! Выпало {secret}.")

    earned = calculate_ruletka_reward(correct, state)
    passive = state["upgrade5"] * RULETTA_UPGRADE5_BONUS
    total_earned = earned + passive

    if earned > 0:
        print(f"Угадал {correct} раз(а)! +{earned} очков!")
    else:
        print("Ни разу не угадал.")

    if passive > 0:
        print(f"Пассивный доход: +{passive} очков!")

    if total_earned > 0:
        state["points"] += total_earned
        print(f"Всего за раунд: +{total_earned} очков!")
    elif passive == 0:
        print("Очков нет.")


def print_ruletka_menu(state):
    print(f"\nОчки: {state['points']} / {RULETTA_GOAL}")
    print(f"1 — +{RULETTA_UPGRADE1_BONUS} за угадывание (ур. {state['upgrade1']}) — {get_upgrade1_cost(state)} очков")
    print(f"2 — +{int(RULETTA_UPGRADE2_BONUS * 100)}% шанс (ур. {state['upgrade2']}) — {get_upgrade2_cost(state)} очков")
    print(f"3 — +{int(RULETTA_UPGRADE3_BONUS * 100)}% к награде (ур. {state['upgrade3']}) — {get_upgrade3_cost(state)} очков")
    if is_upgrade5_unlocked(state):
        print(
            f"5 — +{RULETTA_UPGRADE5_BONUS} пассивно за игру (ур. {state['upgrade5']}) "
            f"— {get_upgrade5_cost(state)} очков"
        )
    if is_upgrade6_unlocked(state):
        print(
            f"6 — +{int(RULETTA_UPGRADE6_BONUS_2 * 100)}% за 2 угадывания, "
            f"+{int(RULETTA_UPGRADE6_BONUS_3 * 100)}% за 3 (ур. {state['upgrade6']}) "
            f"— {get_upgrade6_cost(state)} очков"
        )
    print("4 — Испытать удачу")


def get_ruletka_choices(state):
    choices = ["1", "2", "3"]
    if is_upgrade5_unlocked(state):
        choices.append("5")
    if is_upgrade6_unlocked(state):
        choices.append("6")
    choices.append("4")
    return tuple(choices)


def play_ruletka():
    state = create_ruletka_state()
    print(f"Цель — набрать {RULETTA_GOAL} очков!")

    while state["points"] < RULETTA_GOAL:
        print_ruletka_menu(state)
        choices = get_ruletka_choices(state)
        prompt = ", ".join(choices)
        while True:
            choice = input(f"Выбери {prompt}: ").strip()
            if choice in choices:
                break
            print(f"Введи {prompt}.")

        if choice == "1":
            buy_upgrade(state, "upgrade1", get_upgrade1_cost(state))
        elif choice == "2":
            buy_upgrade(state, "upgrade2", get_upgrade2_cost(state))
        elif choice == "3":
            buy_upgrade(state, "upgrade3", get_upgrade3_cost(state))
        elif choice == "5":
            buy_upgrade(state, "upgrade5", get_upgrade5_cost(state))
        elif choice == "6":
            buy_upgrade(state, "upgrade6", get_upgrade6_cost(state))
        else:
            play_ruletka_round(state)
            if state["points"] >= RULETTA_GOAL:
                break

    print(f"Победа! Ты набрал {state['points']} очков!")


name = input("Как тебя зовут? ").strip()

if name == "":
    name = "друг"

print(f"Привет, {name}!")

mood = input("Как дела? ").strip().lower()

if mood == "":
    print("Надеюсь, все хорошо :)")
elif mood in ("хорошо", "нормально", "отлично", "супер"):
    print("Класс, рад это слышать!")
else:
    print("Понял тебя. Спасибо, что поделился.")

plan = input("Что будем делать? ").strip().lower()

if plan == "":
    print("Тогда просто поболтаем :)")
elif plan == "igrat":
    play_game()
elif plan == "ruletka":
    play_ruletka()
else:
    print(f"Отлично, давай {plan}!")
