<?php
$root = dirname(__DIR__);
foreach (['store.php','domain.php','public/router.php','tests/build.php','tests/domain.php','tests/http.php'] as $f) {
    passthru('php -l '.escapeshellarg($root.'/'.$f), $code); if ($code) exit($code);
}
foreach (['public/api.mjs','public/app.mjs'] as $f) {
    passthru('node --check '.escapeshellarg($root.'/'.$f), $code); if ($code) exit($code);
}
json_decode(file_get_contents($root.'/fixtures/desk.json'), true, 512, JSON_THROW_ON_ERROR);
echo "Build checks passed\n";
