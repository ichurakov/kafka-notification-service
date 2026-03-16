WITH templates AS MATERIALIZED (
    INSERT INTO notification_template (
                                       id, code, name, description, event_type, channel,
                                       subject_template, body_template, variables, is_active,
                                       priority, metadata, created_at, updated_at, created_by, organization_id
        )
        SELECT gen_random_uuid(),
               concat('EVT_', trunc(random() * 9999)::int),
               'Template ' || trunc(random() * 100)::int,
               'Dummy description for template',
               (ARRAY [
                   'StudentEnrolled',
                   'ContractCreated',
                   'InvoiceIssued',
                   'PaymentReceived',
                   'InvoiceOverdue',
                   'SchedulePublished',
                   'ScheduleChanged',
                   'LessonReminder',
                   'AssignmentCreated',
                   'AssignmentGraded',
                   'ProgramApproved',
                   'ProgramRejected',
                   'DocumentReady',
                   'ActSigned',
                   'ContractTerminated'
                   ])[floor(random() * 15 + 1)::int],
               (ARRAY ['EMAIL','SMS','PUSH','IN_APP'])[floor(random() * 4 + 1)::int]::notification_channel_enum,
               'Subject for ' || trunc(random() * 100)::int,
               'Body for ' || trunc(random() * 100)::int,
               jsonb_build_object('user_name', 'John', 'amount', trunc(random() * 1000)),
               TRUE,
               (ARRAY ['LOW','NORMAL','HIGH','CRITICAL'])[floor(random() * 4 + 1)::int]::notification_priority_enum,
               jsonb_build_object('ttl', 3600, 'collapse_key', 'key_' || trunc(random() * 100)::int),
               now() - (random() * interval '7 days'),
               now(),
               gen_random_uuid(),
               gen_random_uuid()
        FROM generate_series(1, 10)
        RETURNING id, event_type, channel, priority, code, organization_id)

   , prefs AS MATERIALIZED (
    INSERT INTO user_notification_preference (
                                              id, user_id, event_type, channel, is_enabled, created_at, updated_at,
                                              organization_id
        )
        SELECT gen_random_uuid(),
               gen_random_uuid(),
               t.event_type,
               t.channel::notification_channel_enum,
               (random() < 0.8),
               now() - random() * interval '14 days',
               now(),
               t.organization_id
        FROM templates t
                 CROSS JOIN generate_series(1, 2)
        RETURNING id)

INSERT
INTO notification (id, template_id, recipient_id, channel, status, priority, subject, body,
                   recipient_address, source_event_id, source_event_type,
                   retry_count, max_retries, last_error,
                   sent_at, delivered_at, read_at, expires_at,
                   metadata, created_at, organization_id)
SELECT gen_random_uuid(),
       t.id,
       gen_random_uuid(),
       t.channel::notification_channel_enum,
       (ARRAY ['PENDING','QUEUED','SENDING','SENT','DELIVERED','FAILED','BOUNCED','CANCELLED'])[floor(random() * 8 + 1)::int]::notification_status_enum,
       t.priority::notification_priority_enum,
       'Rendered subject ' || t.code,
       'Rendered body for ' || t.code,
       CASE
           WHEN t.channel = 'EMAIL' THEN 'user' || floor(random() * 100)::text || '@example.com'
           ELSE '+1' || (100000000 + floor(random() * 899999999))::text
           END,
       gen_random_uuid(),
       t.event_type,
       floor(random() * 4),
       3,
       NULL,
       now() - random() * interval '5 days',
       now() - random() * interval '5 days',
       NULL,
       now() + random() * interval '7 days',
       jsonb_build_object('deep_link', '/path/' || floor(random() * 100)),
       now(),
       t.organization_id
FROM templates t
         CROSS JOIN generate_series(1, 3);

INSERT INTO notification_digest_config (id, user_id, role, digest_type, schedule_cron, channel, is_active,
                                        organization_id, created_at, updated_at)
SELECT gen_random_uuid(),
       gen_random_uuid(),
       (ARRAY ['STUDENT','TEACHER','ADMIN','DIRECTOR'])[floor(random() * 4 + 1)::int]::text,
       (ARRAY ['DAILY','WEEKLY'])[floor(random() * 2 + 1)::int]::digest_type_enum,
       CASE WHEN random() < 0.5 THEN '0 8 * * *' ELSE '0 9 * * 1' END,
       'EMAIL'::digest_channel_enum,
       TRUE,
       gen_random_uuid(),
       now() - (random() * interval '30 days'),
       now()
FROM generate_series(1, 10);