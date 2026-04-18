# Test script for Sai AI Assistant - Social Media Features

from command_parser import parse_command

def test_social_media():
    print("🧪 Testing Sai AI Assistant Social Media Features")
    print("=" * 50)

    # Test opening social media
    print("\n📱 Testing Social Media Opening:")
    commands = [
        "open whatsapp",
        "open instagram",
        "open facebook"
    ]

    for cmd in commands:
        print(f"Command: '{cmd}'")
        result = parse_command(cmd)
        print(f"Result: {result}")
        print("-" * 30)

    # Test searching on social media
    print("\n🔍 Testing Social Media Search:")
    search_commands = [
        "search instagram for cats",
        "search facebook for news",
        "search whatsapp for friends"
    ]

    for cmd in search_commands:
        print(f"Command: '{cmd}'")
        result = parse_command(cmd)
        print(f"Result: {result}")
        print("-" * 30)

    print("\n✅ All tests completed!")
    print("\n💡 Note: Browser windows will open for actual functionality.")
    print("   In a real scenario, these would open your default browser.")

if __name__ == "__main__":
    test_social_media()