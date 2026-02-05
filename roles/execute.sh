#!/bin/bash

# Checking for variables
if [ -z "$ANALYST_NAMES" ]; then
  echo "ERROR: ANALYST_NAMES not set!"
  exit 1
fi

# Parsing ANALYST_NAMES
IFS=',' read -ra NAMES <<< "$ANALYST_NAMES"
ANALYST_ARRAY=""
for name in "${NAMES[@]}"; do
  name=$(echo "$name" | xargs)
  ANALYST_ARRAY+="'$name',"
done
ANALYST_ARRAY=${ANALYST_ARRAY%,}

# Generating temporary sql file
cat > /tmp/generated_script.sql <<EOF
-- Creating analytic role (if it doesn't exist)
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analytic') THEN
    CREATE ROLE analytic NOLOGIN;
    RAISE NOTICE 'Role analytic created';
  ELSE
    RAISE NOTICE 'Role analytic already exists';
  END IF;
END;
\$\$;

-- Assigning role rights
GRANT USAGE ON SCHEMA public TO analytic;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytic;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO analytic;

-- Creating users and assigning them a role
DO \$\$
DECLARE
  names text[] := ARRAY[${ANALYST_ARRAY}];
  nm text;
BEGIN
  FOREACH nm IN ARRAY names LOOP
    BEGIN
      -- Creating the user
      EXECUTE format('CREATE USER %I WITH PASSWORD %L INHERIT', 
                    nm, nm || '_123');
      RAISE NOTICE 'User % created', nm;
      
      -- Assigning the role
      EXECUTE format('GRANT analytic TO %I', nm);
      RAISE NOTICE 'Granted analytic role to %', nm;
    EXCEPTION
      WHEN duplicate_object THEN
        RAISE NOTICE 'User % already exists, skipping creation', nm;
        -- Trying to assign a role anyway
        BEGIN
          EXECUTE format('GRANT analytic TO %I', nm);
          RAISE NOTICE 'Granted analytic role to existing user %', nm;
        EXCEPTION WHEN OTHERS THEN
          RAISE NOTICE 'Failed to grant role to %: %', nm, SQLERRM;
        END;
    END;
  END LOOP;
END;
\$\$;
EOF

# Executing the script
PGPASSWORD="$POSTGRES_PASSWORD" psql -h "$POSTGRES_CONTAINER_NAME" \
  -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/generated_script.sql