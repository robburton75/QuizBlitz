-- The caller holds the control row with UPDLOCK,HOLDLOCK until commit.
-- Keep all times on the SQL Server UTC clock, including during a preview.
DECLARE @now datetime2 = SYSUTCDATETIME(), @until datetime2, @rest datetime2,
        @pause nvarchar(200), @count int, @leaseEnd datetime2, @last datetime2,
        @minimum datetime2;
SELECT @pause=PauseReason, @until=UntilUtc, @rest=RestUntil,
       @count=BatchCount, @leaseEnd=LeaseEnd
FROM youtube.Control WHERE Id=1;
IF @apply=1 AND @leaseEnd>@now THROW 51003,'Worker active. Wait for the current request to finish.',1;

-- Record a minimum for a pre-existing block using the original request time.
-- The old worker could also store the time it received the error in UntilUtc.
IF @pause='Blocked'
BEGIN
  SELECT @last=MAX(Started) FROM youtube.RequestLog WHERE Outcome='Blocked';
  IF @last IS NOT NULL
  BEGIN
    IF @until BETWEEN @last AND DATEADD(second,120,@last) SET @last=@until;
    SET @minimum=DATEADD(second,@cooldown,@last);
    IF @until IS NULL OR @until<@minimum SET @until=@minimum;
  END
  ELSE IF @until IS NULL SET @until=DATEADD(second,@cooldown,@now);
END;

-- If the smaller batch is already full, honour a rest from the last caption.
-- Also extend an existing short rest. Never erase the rolling request log.
IF @count>=@batchSize OR (@count=0 AND @rest IS NOT NULL)
BEGIN
  SELECT @last=MAX(Started) FROM youtube.RequestLog WHERE Kind='caption';
  SET @minimum=DATEADD(minute,@restMinutes,COALESCE(@last,@now));
  IF (@last IS NOT NULL OR @count>=@batchSize) AND @minimum>@now AND (@rest IS NULL OR @rest<@minimum) SET @rest=@minimum;
  IF @count>=@batchSize SET @count=0;
END;

IF @apply=1
  UPDATE youtube.Control
  SET GapSeconds=@gapSeconds, HourCap=@hourCap, DayCap=@dayCap,
      BatchSize=@batchSize, RestMinutes=@restMinutes, BatchCount=@count,
      RestUntil=@rest, UntilUtc=@until
  WHERE Id=1;

SELECT @gapSeconds AS GapSeconds, @hourCap AS HourCap, @dayCap AS DayCap,
       @batchSize AS BatchSize, @restMinutes AS RestMinutes, @count AS BatchCount,
       @rest AS RestUntil, @pause AS PauseReason, @until AS UntilUtc;
