import asyncio
from evdev import ecodes, InputDevice
from virtual_controller import GamepadMapper

KEYBOARD_PATH = '/dev/input/event23'
keyboard = InputDevice(KEYBOARD_PATH)
keyboard.grab() #prevent other programs from receiving events from this device
gamepad_mapper = GamepadMapper("Virtual Gamepad")

async def listen_keyboard(dev: InputDevice):
    print('Keyboard listener started, waiting for events...')
    async for ev in dev.async_read_loop():
        print(ev)
        if ev.type != ecodes.EV_KEY:
            continue
        gamepad_mapper.map_key(ev.code, ev.value)
            
def main():
    asyncio.run(listen_keyboard(keyboard))

if __name__ == "__main__":
    print('Starting keyboard listener...')
    main()
    print('Keyboard listener stopped.')

