#!/usr/bin/env python3
"""
Test script to verify all systems are operational
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        import main
        from services.openrouter_client import openrouter_client
        from services.game_manager import game_manager
        from services.image_service import image_service
        from agents.game_constructor import GameConstructor
        from agents.dm import run_dm_turn
        from agents.npc import process_npc_message
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_config():
    """Test configuration"""
    print("\nTesting configuration...")
    try:
        from config import config

        if not config.OPENROUTER_KEY:
            print("✗ OPENROUTER_KEY not set in env.env")
            return False

        print(f"✓ OpenRouter API key configured: {config.OPENROUTER_KEY[:10]}...")
        print(f"✓ GC Model: {config.GC_MODEL}")
        print(f"✓ DM Model: {config.DM_MODEL}")
        print(f"✓ NPC Model: {config.NPC_MODEL}")
        print(f"✓ Image Model: {config.IMAGE_MODEL}")
        return True
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False


def test_storage():
    """Test storage directories"""
    print("\nTesting storage directories...")
    try:
        from config import config
        from pathlib import Path

        dirs = [
            (config.SAVES_DIR, "Saves"),
            (config.ASSETS_DIR, "Assets"),
            (config.MEMORIES_DIR, "Memories")
        ]

        for dir_path, name in dirs:
            path = Path(dir_path)
            if path.exists():
                print(f"✓ {name} directory exists: {dir_path}")
            else:
                print(f"✗ {name} directory missing: {dir_path}")
                return False

        return True
    except Exception as e:
        print(f"✗ Storage test failed: {e}")
        return False


def test_game_manager():
    """Test game manager functionality"""
    print("\nTesting game manager...")
    try:
        from services.game_manager import game_manager
        from models.game_state import GameConfig

        # Create a test game
        config = GameConfig(
            adventure_length_minutes=20,
            theme="Test Adventure"
        )
        game = game_manager.create_game(config)

        print(f"✓ Created test game: {game.game_id}")

        # Test save
        success = game_manager.save_game(game.game_id)
        if success:
            print(f"✓ Saved game successfully")
        else:
            print(f"✗ Failed to save game")
            return False

        # Test load
        loaded_game = game_manager.load_game(game.game_id)
        if loaded_game:
            print(f"✓ Loaded game successfully")
        else:
            print(f"✗ Failed to load game")
            return False

        # Test list saves
        saves = game_manager.list_saves()
        print(f"✓ Found {len(saves)} saved game(s)")

        return True
    except Exception as e:
        print(f"✗ Game manager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tools():
    """Test that all tool definitions are valid"""
    print("\nTesting tool definitions...")
    try:
        from tools.gc_tools import GC_TOOLS
        from tools.dm_tools import DM_TOOLS
        from tools.npc_tools import NPC_TOOLS

        print(f"✓ GC Tools: {len(GC_TOOLS)} tools defined")
        print(f"✓ DM Tools: {len(DM_TOOLS)} tools defined")
        print(f"✓ NPC Tools: {len(NPC_TOOLS)} tools defined")

        return True
    except Exception as e:
        print(f"✗ Tool test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("AI RPG System Test")
    print("=" * 60)

    tests = [
        test_imports,
        test_config,
        test_storage,
        test_game_manager,
        test_tools,
    ]

    results = []
    for test in tests:
        results.append(test())

    print("\n" + "=" * 60)
    print(f"Results: {sum(results)}/{len(results)} tests passed")

    if all(results):
        print("✓ All systems operational!")
        print("\nYou can now start the backend and frontend:")
        print("  Backend:  cd backend && python3 main.py")
        print("  Frontend: cd frontend && npm run dev")
        return 0
    else:
        print("✗ Some tests failed. Please fix issues before running.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
