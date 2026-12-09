USE student_db ;

CREATE TABLE students (
    reg_no INT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    course_name VARCHAR(50) NOT NULL,
    total_fees DECIMAL(10,2) NOT NULL,
    paid_fees DECIMAL(10,2) NOT NULL DEFAULT 0,
    CHECK (total_fees >= 0),
    CHECK (paid_fees >= 0 AND paid_fees <= total_fees)
);

INSERT INTO students
(reg_no, student_name, course_name, total_fees, paid_fees)
VALUES
(101, 'Amit Sharma', 'Python', 25000, 25000),
(102, 'Priya Patil', 'Data Analytics', 35000, 20000),
(103, 'Rahul Verma', 'Python', 25000, 15000),
(104, 'Sneha Joshi', 'Data Science', 45000, 45000),
(105, 'Rohit Kumar', 'Power BI', 20000, 10000),
(106, 'Pooja Singh', 'Data Analytics', 35000, 35000),
(107, 'Akash Pawar', 'Python', 25000, 5000),
(108, 'Neha Gupta', 'Data Science', 45000, 25000),
(109, 'Vikas More', 'Power BI', 20000, 20000),
(110, 'Kiran Deshmukh', 'Data Analytics', 35000, 15000),
(111, 'Snehal Kale', 'Python', 25000, 25000),
(112, 'Sagar Jadhav', 'Data Science', 45000, 10000),
(113, 'Anjali Shah', 'Power BI', 20000, 5000),
(114, 'Nikhil Jain', 'Data Analytics', 35000, 35000),
(115, 'Meera Kulkarni', 'Python', 25000, 10000),
(116, 'Omkar Shinde', 'Data Science', 45000, 45000),
(117, 'Riya Pawar', 'Power BI', 20000, 15000),
(118, 'Kunal Mehta', 'Data Analytics', 35000, 25000),
(119, 'Swati More', 'Python', 25000, 20000),
(120, 'Manish Yadav', 'Data Science', 45000, 30000);

SELECT * FROM students ;