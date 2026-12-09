"""Run the Paimon Telegram bot when the package is executed as a module.

Allows the bot to be started with 'python -m paimon_bot'.
"""

from paimon_bot.main import main

if __name__ == "__main__":
    main()
