from engine import process_files_mode1, process_files_mode2, process_files_mode3

if __name__ == "__main__":
    mode = input("Введите режим работы: 1, 2 или 3: ")
    if mode == "1":

        process_files_mode1()
    elif mode == "2":
        process_files_mode2()
    elif mode == "3":
        process_files_mode3()
