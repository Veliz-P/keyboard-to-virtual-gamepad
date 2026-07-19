import asyncio
from evdev import ecodes, InputDevice
from virtual_controller import GamepadMapper
from keyboard_picker import KeyboardPicker

keyboard_picker = KeyboardPicker()
gamepad_mapper = GamepadMapper("Virtual Gamepad")

async def listen_keyboard(dev: InputDevice):
    print('Keyboard listener started, waiting for events...')
    async for ev in dev.async_read_loop():
        print(ev)
        if ev.type != ecodes.EV_KEY:
            continue
        gamepad_mapper.map_key(ev.code, ev.value)
            
def main():
    keyboard = keyboard_picker.pick_keyboard()
    keyboard.grab() #prevent other programs from receiving events from this device
    asyncio.run(listen_keyboard(keyboard))

if __name__ == "__main__":
    print('Starting keyboard listener...')
    main()
    print('Keyboard listener stopped.')

