---
name: timesheet
description: TODO: This skill is used to check our company timesheet.
---

# Timesheet Stats By Name
Input : 
- Google Spreadsheet URL
- Name

For example: 
- Google Spreadsheet URL : This is URL for Mediacom project timesheet: https://docs.google.com/spreadsheets/d/1JPSWBKNF4ylGxnB-1D-cOjWppBmShxX1ABL42mxVFjs/edit?gid=622703132
Spreadsheet ID : 1JPSWBKNF4ylGxnB-1D-cOjWppBmShxX1ABL42mxVFjs 
Sheet ID : 622703132
- Name : Khoa

Steps:
- Each project has a Google Sheet timesheet.
- Download this spreadsheet into CSV using this command 'gog sheets download 1JPSWBKNF4ylGxnB-1D-cOjWppBmShxX1ABL42mxVFjs --format=csv'
- CSV format example: 
Date,Name,Details,SOW,Time Consumed,,SOW,TOTAL HOURS
3-Mar,Khoa,PROD deployment preparation,SOW 3,2,,SOW 1,0.00

Date : 3-Mar
Name : Khoa
Time Consumed : 2

- You could calculate total hours of each name and display the stats
Name : Total Hours

