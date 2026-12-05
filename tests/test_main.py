from homelab_server import main


def test_main(capsys):
    main()
    console_output = capsys.readouterr().out
    assert console_output.startswith("Hello from homelab-server!")
