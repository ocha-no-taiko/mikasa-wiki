<?php
// php -S 用のルーター。/wiki/記事名 を index.php に渡し、/mikasa-assets/ はこのフォルダの assets/ から返す。
$path = rawurldecode( parse_url( $_SERVER['REQUEST_URI'], PHP_URL_PATH ) );

if ( str_starts_with( $path, '/mikasa-assets/' ) ) {
	$file = realpath( __DIR__ . '/assets/' . substr( $path, strlen( '/mikasa-assets/' ) ) );
	if ( $file && str_starts_with( $file, __DIR__ . '/assets/' ) && is_file( $file ) ) {
		$types = [ 'svg' => 'image/svg+xml', 'png' => 'image/png', 'jpg' => 'image/jpeg', 'css' => 'text/css' ];
		header( 'Content-Type: ' . ( $types[pathinfo( $file, PATHINFO_EXTENSION )] ?? 'application/octet-stream' ) );
		readfile( $file );
		return true;
	}
	http_response_code( 404 );
	return true;
}

// トップは config.json の site.main_page の記事へ
if ( $path === '/' ) {
	$mikasaConfig = json_decode( file_get_contents( __DIR__ . '/config.json' ), true );
	header( 'Location: /wiki/' . rawurlencode( str_replace( ' ', '_', $mikasaConfig['site']['main_page'] ) ), true, 302 );
	return true;
}

if ( str_starts_with( $path, '/wiki/' ) ) {
	$_SERVER['SCRIPT_NAME'] = '/index.php';
	$_SERVER['SCRIPT_FILENAME'] = $_SERVER['DOCUMENT_ROOT'] . '/index.php';
	require $_SERVER['DOCUMENT_ROOT'] . '/index.php';
	return true;
}

// load.php・api.php・skins/ の画像などはそのまま
return false;
