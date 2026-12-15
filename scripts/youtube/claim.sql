-- Called inside the same transaction as the log insert and lease update.
DECLARE @now datetime2=SYSUTCDATETIME(), @target nvarchar(400)=@url, @attempt int=0,
 @stop nvarchar(200), @wait datetime2, @gap int, @hour int, @day int;
SELECT @stop=PauseReason,@wait=CASE WHEN @kind='caption' THEN RestUntil END,
 @gap=CASE WHEN @kind='caption' THEN GapSeconds ELSE 30 END,
 @hour=CASE WHEN @kind='caption' THEN HourCap ELSE 10 END,
 @day=CASE WHEN @kind='caption' THEN DayCap ELSE 30 END
FROM youtube.Control WITH(UPDLOCK,HOLDLOCK) WHERE Id=1;
IF @stop IS NOT NULL BEGIN SELECT @stop AS StopReason; RETURN; END;
IF EXISTS(SELECT 1 FROM youtube.Control WHERE LeaseEnd>@now)
 BEGIN SELECT 'Worker already running' AS StopReason; RETURN; END;
-- An interrupted process leaves its reservation counted.
UPDATE youtube.RequestLog SET Outcome='Interrupted' WHERE Outcome IS NULL;
UPDATE youtube.Video SET Download=CASE WHEN Attempts>=3 THEN 'Failed' ELSE 'Deferred' END,
 RetryAt=DATEADD(minute,15,@now) WHERE Download='Downloading';
IF @kind='caption' BEGIN
 SELECT TOP(1) @target=VideoId,@attempt=Attempts+1 FROM youtube.Video v
 WHERE (Download='Pending' OR (Download='Deferred' AND RetryAt<=@now))
 AND (@sourceId=0 OR EXISTS (SELECT 1 FROM youtube.VideoSource vs
      WHERE vs.SourceId=@sourceId AND vs.VideoId=v.VideoId))
 ORDER BY Discovered,VideoId;
 IF @target IS NULL BEGIN SELECT 'No eligible episodes' AS StopReason; RETURN; END;
END;
SELECT @wait=MAX(t) FROM (
 SELECT @wait t
 UNION ALL SELECT DATEADD(second,@gap,MAX(Started)) FROM youtube.RequestLog WHERE Kind=@kind
 UNION ALL SELECT DATEADD(hour,1,MIN(Started)) FROM youtube.RequestLog
 WHERE Kind=@kind AND Started>DATEADD(hour,-1,@now) HAVING COUNT(*)>=@hour
 UNION ALL SELECT DATEADD(day,1,MIN(Started)) FROM youtube.RequestLog
 WHERE Kind=@kind AND Started>DATEADD(day,-1,@now) HAVING COUNT(*)>=@day
) limits;
IF @wait>@now BEGIN SELECT DATEDIFF(second,@now,@wait)+1 AS WaitSeconds; RETURN; END;
INSERT youtube.RequestLog(Token,Kind,Target) VALUES(@token,@kind,@target);
UPDATE youtube.Control SET Lease=@token,LeaseEnd=DATEADD(minute,5,@now) WHERE Id=1;
IF @kind='caption' BEGIN
 UPDATE youtube.Control SET RestUntil=CASE WHEN BatchCount+1>=BatchSize THEN DATEADD(minute,RestMinutes,@now) ELSE RestUntil END,
 BatchCount=CASE WHEN BatchCount+1>=BatchSize THEN 0 ELSE BatchCount+1 END WHERE Id=1;
 UPDATE youtube.Video SET Download='Downloading',Attempts=@attempt WHERE VideoId=@target COLLATE Latin1_General_100_BIN2;
END;
SELECT @target AS Target,@attempt AS Attempt;
