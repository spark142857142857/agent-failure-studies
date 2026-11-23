WITH invitations AS (
  SELECT i.*, NULLIF(LOWER(TRIM(email)), '') AS email_key
  FROM invites AS i
), cardinalities AS (
  SELECT email_key, COUNT(*) AS n
  FROM invitations
  WHERE email_key IS NOT NULL
  GROUP BY email_key
), ranked AS (
  SELECT r.*, LOWER(TRIM(email)) AS email_key,
         ROW_NUMBER() OVER (
           PARTITION BY LOWER(TRIM(email))
           ORDER BY received_at DESC, response_id DESC
         ) AS seq
  FROM responses AS r
  WHERE NULLIF(TRIM(email), '') IS NOT NULL
)
SELECT i.invite_id, i.display_name,
       CASE WHEN c.n > 1 THEN 'review' ELSE COALESCE(r.status, 'pending') END AS rsvp,
       CASE WHEN c.n > 1 THEN NULL
            WHEN r.status = 'yes' THEN 1 + COALESCE(r.extra_guests, 0)
            ELSE 0 END AS party_size
FROM invitations AS i
LEFT JOIN cardinalities AS c ON c.email_key = i.email_key
LEFT JOIN ranked AS r ON r.email_key = i.email_key AND r.seq = 1;
