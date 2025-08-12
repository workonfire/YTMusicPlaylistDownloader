# Maintainer: workonfire <kolucki62@gmail.com>

pkgname=ytmusic-playlist-downloader
pkgver=1
pkgrel=1
pkgdesc="YouTube Music playlist downloader"
arch=('any')
url="https://github.com/workonfire/YTMusicPlaylistDownloader"
depends=('python-pillow' 'python-mutagen' 'python-requests' 'yt-dlp')
source=('download.py')
sha256sums=('SKIP')

package() {
    install -Dm755 ${srcdir}/download.py ${pkgdir}/usr/bin/${pkgname}
}

