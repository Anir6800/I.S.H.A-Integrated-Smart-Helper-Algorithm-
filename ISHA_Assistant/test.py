import speech_recognition as sr


def test_mic():
    r = sr.Recognizer()
    mics = sr.Microphone.list_microphone_names()

    print("--- AVAILABLE MICROPHONES ---")
    for i, mic_name in enumerate(mics):
        print(f"Index {i}: {mic_name}")
    print("-----------------------------")

    index = int(input("Enter the Index number of your microphone (e.g., 1): "))

    print(f"\nUsing Microphone Index {index}...")
    with sr.Microphone(device_index=index) as source:
        print(">> Please calibrate... stay silent for 1 second.")
        r.adjust_for_ambient_noise(source, duration=1)
        print(">> SAY SOMETHING NOW!")
        try:
            audio = r.listen(source, timeout=5)
            print(">> Audio captured. Sending to Google...")
            text = r.recognize_google(audio)
            print(f">> SUCCESS! I heard: '{text}'")
        except sr.UnknownValueError:
            print(">> Error: Audio captured, but words not recognized (Too quiet?).")
        except sr.RequestError:
            print(">> Error: No Internet connection for Google API.")
        except Exception as e:
            print(f">> Critical Error: {e}")


if __name__ == "__main__":
    test_mic()