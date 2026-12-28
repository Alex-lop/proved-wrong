import os, sys


def main():
    if sys.argv[1:2] == ["ask"]:
        from .ask import main
        main(sys.argv[2:])
        sys.stdout.flush()
        os._exit(0)  # otherwise Python waits for models we've stopped listening to
    elif sys.argv[1:2] == ["attack"]:
        from .attack import main
        sys.exit(main(sys.argv[2:]))
    else:
        from .app import main
        main()


if __name__ == "__main__":
    main()
