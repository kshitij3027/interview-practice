<?php
declare(strict_types=1);
require_once __DIR__.'/../store.php';
require_once __DIR__.'/../domain.php';
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if ($path === '/' || in_array($path, ['/index.html','/app.mjs','/api.mjs','/style.css'], true)) return false;
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function queryValue(string $key): string {
    $v = $_GET[$key] ?? '';
    if (!is_string($v)) throw new DeskError(400, 'Invalid query');
    return $v;
}
try {
    $desk = loadDesk();
    $method = $_SERVER['REQUEST_METHOD'];
    if ($method === 'GET' && $path === '/api/teams') $result = $desk['teams'];
    elseif ($method === 'GET' && $path === '/api/tickets') $result = listTickets($desk, queryValue('team'), queryValue('q'));
    elseif ($method === 'POST' && $path === '/api/note') {
        $body = json_decode(file_get_contents('php://input'), true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($body) || !is_string($body['id'] ?? null)) throw new DeskError(400, 'Invalid request');
        $result = editNote($desk, queryValue('team'), $body['id'], $body['revision'] ?? null, $body['note'] ?? null);
        saveDesk($desk);
    } else throw new DeskError(404, 'Route not found');
    echo json_encode($result, JSON_THROW_ON_ERROR);
} catch (DeskError $e) { http_response_code($e->status); echo json_encode(['error'=>$e->getMessage()]); }
catch (JsonException $e) { http_response_code(400); echo '{"error":"Invalid JSON"}'; }
