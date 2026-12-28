import sys

if sys.argv[1:2] == ["ask"]:
    from .ask import main
    main(sys.argv[2:])
else:
    from .app import main
    main()
