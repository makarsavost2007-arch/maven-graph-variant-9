from config import options


if __name__ == "__main__":
    for key, value in vars(options()).items():
        print(f"{key}={value}")
