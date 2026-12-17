<?php
declare(strict_types=1);
function statePath(): string {
    return getenv('CLOCKDESK_STATE') ?: __DIR__.'/.runtime/state.json';
}
function loadDesk(): array {
    $path = statePath();
    return json_decode(file_get_contents(is_file($path) ? $path : __DIR__.'/fixtures/desk.json'), true, 512, JSON_THROW_ON_ERROR);
}
function saveDesk(array $desk): void {
    $path = statePath();
    if (!is_dir(dirname($path))) mkdir(dirname($path), 0775, true);
    $tmp = $path.'.tmp';
    file_put_contents($tmp, json_encode($desk, JSON_THROW_ON_ERROR));
    rename($tmp, $path);
}
