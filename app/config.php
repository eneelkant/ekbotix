<?php

declare(strict_types=1);

/**
 * Ekbotix application configuration.
 * Secrets belong in environment variables — never commit credentials.
 */

return [
    'app_name' => 'Ekbotix',
    'person_name' => 'Neelkant E.',
    'person_full' => 'Neelkant Ekbote',
    'title' => 'Senior Marketing Automation Specialist | MarTech Architect | CRM & AI Automation Consultant',
    'tagline' => 'Engineering Marketing Intelligence. Automating Growth.',
    'base_url' => rtrim(getenv('EKBOTIX_BASE_URL') ?: '', '/'),
    'env' => getenv('EKBOTIX_ENV') ?: 'production',
    'contact_email' => getenv('EKBOTIX_CONTACT_EMAIL') ?: '',
    'github' => 'https://github.com/eneelkant',
    'linkedin' => getenv('EKBOTIX_LINKEDIN') ?: 'https://www.linkedin.com/in/neele/',
    'timezone' => 'UTC',
    'session_name' => 'ekbotix_sess',
    'rate_limit' => [
        'contact' => ['max' => 5, 'window' => 3600],
        'verify' => ['max' => 20, 'window' => 3600],
    ],
    'paths' => [
        'root' => dirname(__DIR__),
        'storage' => dirname(__DIR__) . '/storage',
        'logs' => dirname(__DIR__) . '/storage/logs',
        'rate_limits' => dirname(__DIR__) . '/storage/rate-limits',
    ],
];
