<?php
// mikasa-wiki の追加設定。MediaWiki が作った LocalSettings.php の末尾から読み込まれる。
// 値は config.json で変える（このファイルは編集しなくてよい）。
if ( !defined( 'MEDIAWIKI' ) ) {
	exit;
}

$mikasaConfig = json_decode( file_get_contents( __DIR__ . '/config.json' ), true );
$mikasaSite = $mikasaConfig['site'];

$wgSitename = $mikasaSite['name'];
$wgLanguageCode = $mikasaSite['language'];
$wgServer = 'http://localhost:' . $mikasaConfig['port'];
$wgScriptPath = '';
$wgArticlePath = '/wiki/$1';

wfLoadSkin( 'Vector' );
$wgDefaultSkin = $mikasaSite['skin'];
$wgVectorDefaultSidebarVisibleForAnonymousUser = true;

foreach ( $mikasaConfig['extensions'] as $mikasaExt ) {
	wfLoadExtension( $mikasaExt );
}

// ロゴ: setup.sh が config.json の文字から作る SVG（文字だけ。地球儀のロゴは使わない）
$wgLogos = [
	'1x' => false,
	'wordmark' => [
		'src' => '/mikasa-assets/wordmark.svg',
		'width' => 120,
		'height' => 30,
	],
];

// 閲覧専用に近い設定（書き換えは scripts/import.sh から）
$wgGroupPermissions['*']['edit'] = false;
$wgGroupPermissions['*']['createaccount'] = false;
$wgGroupPermissions['user']['edit'] = true;

$wgUseInstantCommons = false;
$wgEnableUploads = false;
$wgShowExceptionDetails = true;
