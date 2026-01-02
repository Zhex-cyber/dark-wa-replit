{ pkgs }: {
    deps = [
        pkgs.nodejs-18_x
        pkgs.python3
        pkgs.git
        pkgs.wget
        pkgs.curl
        pkgs.nano
        pkgs.xorg.xrdp
        pkgs.xfce.xfce4-session
        pkgs.xfce.xfce4-terminal
        pkgs.firefox
        pkgs.tightvncserver
        pkgs.websockify
        pkgs.novnc
    ];
    
    env = {
        LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
            pkgs.stdenv.cc.cc.lib
            pkgs.zlib
            pkgs.glibc
        ];
    };
}