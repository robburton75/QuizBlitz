-- A video may belong to multiple sources. Count it once within each source.
SELECT s.Id, s.Url, COUNT(v.VideoId) AS Videos,
       COUNT(CASE WHEN v.Download='Pending' THEN 1 END) AS Pending,
       COUNT(CASE WHEN v.Analysis='AwaitingAnalysis' THEN 1 END) AS ReadyToExport,
       COUNT(b.BatchId) AS Imported,
       COALESCE(SUM(b.RowsInserted),0) AS Inserted,
       COALESCE(SUM(b.RowsForReview),0) AS ForReview,
       COALESCE(SUM(b.RowsDuplicate),0) AS Duplicates,
       CAST(60.0 * SUM(CASE WHEN v.Seconds>0 THEN b.RowsInserted END)
         / NULLIF(SUM(CASE WHEN b.BatchId IS NOT NULL AND v.Seconds>0 THEN CAST(v.Seconds AS bigint) END),0)
         AS decimal(12,2)) AS InsertedPerMinute
FROM youtube.Source s
LEFT JOIN youtube.VideoSource vs ON vs.SourceId=s.Id
LEFT JOIN youtube.Video v ON v.VideoId=vs.VideoId
LEFT JOIN ingest.Batch b ON b.BatchId=v.ImportId
GROUP BY s.Id,s.Url ORDER BY s.Id;

SELECT v.ExportId, COUNT(*) AS Videos,
       COUNT(CASE WHEN v.Analysis='Analysing' THEN 1 END) AS AwaitingImport,
       COUNT(b.BatchId) AS Imported, COALESCE(SUM(b.RowsRead),0) AS RowsRead,
       COALESCE(SUM(b.RowsInserted),0) AS Inserted,
       COALESCE(SUM(b.RowsForReview),0) AS ForReview,
       COALESCE(SUM(b.RowsDuplicate),0) AS Duplicates
FROM youtube.Video v
LEFT JOIN ingest.Batch b ON b.BatchId=v.ImportId
WHERE v.ExportId IS NOT NULL
GROUP BY v.ExportId ORDER BY MAX(v.Discovered) DESC;
