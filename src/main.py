from config import options
from repository import Maven


if __name__ == "__main__":
    args = options()
    print(*Maven(args.repo).children(args.package + ":" + args.version),
          sep="\n")
