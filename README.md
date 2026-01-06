# CoinPoker HUD (WIP)

A HUD (heads up display) application designed for CoinPoker using Python and PySide6.

## Features

Hand history parser: Parses any given hand history in the CoinPoker hand history format and logs all cash game players' stats into a local MySQL database.

OCR Screening: When there are CoinPoker tabs open, the program will constantly scan those tabs for a player note screen. If a player note screen is found it will use an OCR tool to read and return the player's name.

GUI: When the OCR tool is able to read a player's name, the PySide application will display the name, their VPIP, 3bet percentage, and fold to 3bet percentage (all based on the MySQL database).

## Tech stack

Languages: Python -- Framework: PySide6

## How To Parse a Hand History

At the moment there is no smooth / quick way to parse a hand history, this will be implemented in the future. But at the moment in order to do so you must: 

1. Create a local MySQL server/database. Two tables are required in the database, one called users which has column names: id (INT, KEY COLUMN), user (VARCHAR), VPIPnumerator (INT), VPIPdenominator (INT), _3BETnumerator (INT), _3BETdenominator (INT), foldTo3BETnumerator (INT), foldTo3BETdenominator (INT). The second table should be called hands, with a single column named handID (INT, KEY COLUMN).
2. Create a file named .env and add the line: dbpassword={your database password}, and enter the rest of your database information into the mysql-connector in parse.py
3. Enter the appropriate file path to your hand history in parse.py (must be a .txt file and in the CoinPoker format)
4. Now run the following command: python parse.py

## How To Use In-Game

FYI: This tool is completely aligned with the Terms of Service of CoinPoker and does not break any rules.

Once again there is no smooth method of setting this up yet, this will be implemented in the future. But for now you will need to set up a local MySQL database as outlined in "How To Parse a Hand History" above. You will also need to create a file named .env and add the line: dbpassword={your database password}. Finally, enter the appropriate database information into the mysql-connector in hud.py. Now run the following command: python detect.py

The program should now be able to detect whenever there is a player's player note open, and display their stats.
