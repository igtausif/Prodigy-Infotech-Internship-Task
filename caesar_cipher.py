def caesar_cipher(text, shift, mode='encrypt'):
    result = ""

    if mode == 'decrypt':
        shift = -shift

    for char in text:
        if char.isupper():
            result += chr((ord(char) - 65 + shift) % 26 + 65)
        elif char.islower():
            result += chr((ord(char) - 97 + shift) % 26 + 97)
        else:
            result += char  # keep spaces, numbers, punctuation unchanged

    return result


def main():
    print("=== Caesar Cipher Program ===")
    message = input("Enter your message: ")
    shift = int(input("Enter shift value: "))
    choice = input("Encrypt or Decrypt? (e/d): ").strip().lower()

    if choice == 'e':
        result = caesar_cipher(message, shift, 'encrypt')
        print(f"Encrypted message: {result}")
    elif choice == 'd':
        result = caesar_cipher(message, shift, 'decrypt')
        print(f"Decrypted message: {result}")
    else:
        print("Invalid choice. Please enter 'e' or 'd'.")


if __name__ == "_main_":
    main()