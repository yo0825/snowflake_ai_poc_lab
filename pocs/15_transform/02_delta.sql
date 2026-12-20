-- Append once only. For the replay, repeat transformations without inserting.
insert into lab15_raw values
(5,'A',3,120),(6,'B',1,200),(7,'C',1,300),
(8,'D',1,400),(9,'D',1,410),(10,'A',1,100);
alter dynamic table lab15_dt refresh;
