<?php

namespace OPNsense\AIGuard\Api;

use OPNsense\Base\ApiControllerBase;
use OPNsense\AIGuard\General;

class AnalysisController extends ApiControllerBase
{
    public function statusAction(): array
    {
        return $this->runAi(['status']);
    }

    public function anomaliesAction(): array
    {
        return $this->runAi(['list-anomalies']);
    }

    public function incidentsAction(): array
    {
        return $this->runAi(['list-incidents']);
    }

    public function validateAction(): array
    {
        $entityType = (string)$this->request->get('entity_type');
        $entityId = (string)$this->request->get('entity_id');
        $action = (string)$this->request->get('action');
        if (
            !in_array($entityType, ['anomaly', 'incident'], true)
            || $entityId === ''
            || !in_array($action, ['confirm', 'dismiss'], true)
        ) {
            return [
                'status' => 'error',
                'error' => 'invalid validation payload',
                'fields' => ['entity_type', 'entity_id', 'action'],
            ];
        }
        $arguments = [
            'validate',
            '--entity-type', $entityType,
            '--entity-id', $entityId,
            '--action', $action,
            '--decided-by', (string)$this->request->get('decided_by', 'admin'),
            '--comment', (string)$this->request->get('comment', ''),
        ];
        return $this->runAi($arguments);
    }

    private function runAi(array $arguments): array
    {
        $model = new General();
        $database = (string)$model->database;
        if ($database === '') {
            $database = '/var/db/opnsense-ai-guard.sqlite';
        }
        $arguments = array_merge([$arguments[0], '--db', $database], array_slice($arguments, 1));

        $command = '/usr/local/bin/python3 /usr/local/opnsense/scripts/ai_guard/cli.py';
        foreach ($arguments as $argument) {
            $command .= ' ' . escapeshellarg((string)$argument);
        }
        $command .= ' 2>&1';

        if (!function_exists('exec')) {
            return [
                'status' => 'unavailable',
                'error' => 'PHP exec function is disabled',
                'command' => $command,
            ];
        }

        $output = [];
        $returnCode = 0;
        try {
            exec($command, $output, $returnCode);
        } catch (\Throwable $error) {
            return [
                'status' => 'unavailable',
                'error' => $error->getMessage(),
                'command' => $command,
            ];
        }
        $text = implode("\n", $output);
        $decoded = json_decode($text, true);
        if (!is_array($decoded)) {
            return [
                'status' => 'unavailable',
                'error' => $text,
                'return_code' => $returnCode,
                'command' => $command,
            ];
        }
        if (isset($decoded['status'])) {
            $decoded['return_code'] = $returnCode;
            $decoded['command'] = $command;
        }
        return $decoded;
    }
}
