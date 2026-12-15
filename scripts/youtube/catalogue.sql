-- An ID used as a placeholder title must never overwrite a real title.
 DECLARE @items TABLE(VideoId varchar(11) COLLATE Latin1_General_100_BIN2 PRIMARY KEY,Title nvarchar(512),Seconds int);
 INSERT @items SELECT id COLLATE Latin1_General_100_BIN2,MAX(title),MAX(TRY_CONVERT(int,duration))
 FROM OPENJSON(@rows) WITH(id varchar(11),title nvarchar(512),duration float '$.seconds')
 GROUP BY id COLLATE Latin1_General_100_BIN2;
 INSERT youtube.Video(VideoId,Title,Seconds) SELECT * FROM @items i WHERE NOT EXISTS
 (SELECT 1 FROM youtube.Video WITH(UPDLOCK,HOLDLOCK) WHERE VideoId=i.VideoId);
 UPDATE v SET Title=i.Title,Seconds=COALESCE(i.Seconds,v.Seconds) FROM youtube.Video v JOIN @items i ON i.VideoId=v.VideoId WHERE i.Title COLLATE Latin1_General_100_BIN2 <> i.VideoId;
 INSERT youtube.VideoSource SELECT @id,VideoId FROM @items i WHERE NOT EXISTS
 (SELECT 1 FROM youtube.VideoSource WITH(UPDLOCK,HOLDLOCK) WHERE SourceId=@id AND VideoId=i.VideoId);
 UPDATE youtube.Source SET LastScan=SYSUTCDATETIME() WHERE Id=@id;
