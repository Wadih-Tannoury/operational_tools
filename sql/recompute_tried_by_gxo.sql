-- Re-settle tried_by_gxo_after_the_fix under the two-part rule.
--
-- The column used to be TRUE on the documents call alone: a row in
-- wh_document_api_response dated after ko_fix_date. It now also needs a
-- PACKED event in prd_shipmentStatus, because a documents call with no pack
-- behind it is this workflow asking rather than GXO trying.
--
-- The column is sticky by design — once the warehouse has been seen trying,
-- a later run cannot unsay it — so rows marked TRUE under the old rule will
-- never correct themselves. This sets them back to FALSE where there is no
-- PACKED event, and the next run marks the genuine ones again.
--
-- Run it once, after deploying the new scripts/build_ko_monitoring.py and
-- scripts/ko_operational_table.py. The two reads are in different projects,
-- so run it with an account that can read both.
--
--   bq query --use_legacy_sql=false --project_id=tlg-business-intelligence-prd \
--     < sql/recompute_tried_by_gxo.sql

UPDATE `tlg-business-intelligence-prd.til.ko_operational_table` AS T
SET
  tried_by_gxo_after_the_fix = FALSE,
  -- The action follows the fact back. Only this one value is rewritten: a
  -- shipment to cancel is still to be cancelled.
  action_needed_from_gxo = CASE
    WHEN T.action_needed_from_gxo = 'Shipping documents printed, ready to ship'
      THEN 'To print shipping documents'
    ELSE T.action_needed_from_gxo
  END
WHERE IFNULL(T.tried_by_gxo_after_the_fix, FALSE)
  AND NOT EXISTS (
    SELECT 1
    FROM `tlg-wlfs-prd.til.prd_shipmentStatus` AS E
    WHERE UPPER(TRIM(CAST(E.shipmentOrderNumber AS STRING)))
        = UPPER(TRIM(T.shipment_order_number))
      AND UPPER(TRIM(CAST(E.eventType AS STRING))) = 'PACKED'
  );
