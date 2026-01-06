import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

coinpokerdb = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("dbpassword"),
    database="coinpoker"
)

cursor = coinpokerdb.cursor()

path = './coinpokerhud/hands/hand_log_2026-01-05_024136.txt'
file = open(path, 'r', encoding='utf-8', errors='replace')

def getHandID(hand):
    id = ""
    for i in range(16, len(hand[0])):
        c = hand[0][i]
        if c == ':':
            break
        id += c

    cursor.execute(
        "SELECT handID FROM hands WHERE handID = %s",
        (int(id),)
    )
    if cursor.fetchone() is None and ('0.01/0.02' in hand[0] or '0.02/0.05' in hand[0]):
        cursor.execute(
            "INSERT INTO hands (handID) VALUES (%s)",
            (int(id),)
        )
        VPIP_3bet(hand)

def parse(hands):
    hand = []
    for line in hands:
        line = line.replace('\n', '')
        if line == "":
            getHandID(hand)
            hand.clear()
        else:
            hand.append(line)
    
    getHandID(hand)

def VPIP_3bet(hand):
    VPIP = {}
    _3bet = {}
    foldTo3bet = {}
    
    pf = False
    chanceTo3bet = False
    ignore3bet = False
    _4bet = False
    for line in hand:
        if '*** HOLE CARDS ***' in line:
            pf = True
        elif '*** FLOP ***' in line or 'collected' in line:
            pf = False
        elif pf and 'Dealt' not in line and ('raises' in line or 'calls' in line or 'folds' in line):
            name = ""
            for c in range(len(line)):
                ch = line[c]
                if ch == ':':
                    break
                else:
                    name += ch

            if not _4bet and ignore3bet and name in VPIP:
                if 'calls' in line:
                    foldTo3bet[name] = False
                elif 'raises' in line:
                    foldTo3bet[name] = False
                    _4bet = True
                elif 'folds' in line:
                    foldTo3bet[name] = True

            if name not in VPIP and 'folds' in line:
                VPIP[name] = False
            elif name not in VPIP and ('calls' in line or 'raises' in line):
                VPIP[name] = True
            
            if not ignore3bet and chanceTo3bet and 'raises' not in line:
                _3bet[name] = False
            elif not ignore3bet and chanceTo3bet and 'raises' in line:
                _3bet[name] = True
                ignore3bet = True
            if not ignore3bet and 'raises' in line:
                chanceTo3bet = True

    insertTable(VPIP, _3bet, foldTo3bet)

def insertTable(VPIP, _3bet, foldTo3bet):
    for player in VPIP:
        cursor.execute(
            "SELECT id FROM users WHERE user = %s",
            (player,)
        )
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO users (user, VPIPnumerator, VPIPdenominator, _3BETnumerator, _3BETdenominator, foldTo3BETnumerator, foldTo3BETdenominator) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (player, 0, 0, 0, 0, 0, 0)
            )
        
        cursor.execute(
            "UPDATE users SET VPIPdenominator = VPIPdenominator + 1 WHERE user = %s",
            (player,)
        )

        if VPIP[player]:
            cursor.execute(
                "UPDATE users SET VPIPnumerator = VPIPnumerator + 1 WHERE user = %s", 
                (player,)
            )
    
    for player in _3bet:
        cursor.execute(
            "SELECT id FROM users WHERE user = %s",
            (player,)
        )
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO users (user, VPIPnumerator, VPIPdenominator, _3BETnumerator, _3BETdenominator) VALUES (%s, %s, %s, %s, %s)",
                (player, 0, 0, 0, 0)
            )
        
        cursor.execute(
            "UPDATE users SET _3BETdenominator = _3BETdenominator + 1 WHERE user = %s",
            (player,)
        )

        if _3bet[player]:
            cursor.execute(
                "UPDATE users SET _3BETnumerator = _3BETnumerator + 1 WHERE user = %s", 
                (player,)
            )

    for player in foldTo3bet:
        cursor.execute(
            "SELECT id FROM users WHERE user = %s",
            (player,)
        )
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO users (user, VPIPnumerator, VPIPdenominator, _3BETnumerator, _3BETdenominator) VALUES (%s, %s, %s, %s, %s)",
                (player, 0, 0, 0, 0)
            )
        
        cursor.execute(
            "UPDATE users SET foldTo3BETdenominator = foldto3BETdenominator + 1 WHERE user = %s",
            (player,)
        )

        if foldTo3bet[player]:
            cursor.execute(
                "UPDATE users SET foldTo3BETnumerator = foldto3BETnumerator + 1 WHERE user = %s",
                (player,)
            )

    coinpokerdb.commit()

parse(file)