#!/usr/bin/env python3
"""Test script to trigger Game Constructor via WebSocket"""
import asyncio
import websockets
import json
import sys

async def test_gc(game_id: str):
    """Connect to game and wait for GC to complete"""
    uri = f"ws://localhost:8000/ws/{game_id}/test_client"

    print(f"Connecting to {uri}...")

    async with websockets.connect(uri) as websocket:
        print("Connected! Waiting for messages...")

        # Wait for messages
        timeout_seconds = 180  # 3 minutes max
        start_time = asyncio.get_event_loop().time()

        gc_complete = False

        while True:
            try:
                # Check timeout
                if asyncio.get_event_loop().time() - start_time > timeout_seconds:
                    print(f"Timeout after {timeout_seconds} seconds")
                    break

                # Wait for message with timeout
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)

                msg_type = data.get("type")

                if msg_type == "agent_status":
                    agent = data.get("agent", "Unknown")
                    status = data.get("status", "")
                    print(f"[{agent}] {status}")

                elif msg_type == "game_state_update":
                    state = data.get("state", {})
                    if state.get("gc_setup_complete"):
                        gc_complete = True
                        items = len(state.get("codex", {}).get("items", []))
                        controls = len(state.get("dynamic_controls", []))
                        monsters = len(state.get("codex", {}).get("monsters", []))
                        locations = len(state.get("map", {}).get("locations", []))
                        npcs = len([c for c in state.get("characters", {}).values() if c.get("type") == "npc"])

                        print(f"\n✅ GC COMPLETE!")
                        print(f"  NPCs: {npcs}")
                        print(f"  Monsters: {monsters}")
                        print(f"  Locations: {locations}")
                        print(f"  Items: {items}")
                        print(f"  Controls: {controls}")
                        break

            except asyncio.TimeoutError:
                # No message in 5 seconds, continue waiting
                continue
            except Exception as e:
                print(f"Error: {e}")
                break

        if not gc_complete:
            print("\n⚠️  GC did not complete within timeout")
            return False

        return True

if __name__ == "__main__":
    game_id = sys.argv[1] if len(sys.argv) > 1 else "game_be0ec463b4a8"
    success = asyncio.run(test_gc(game_id))
    sys.exit(0 if success else 1)
