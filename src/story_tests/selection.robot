*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser And Create Test References
Suite Teardown    Close Browser
Test Setup        Go To    ${HOME_URL}

*** Test Cases ***
When No References Are Selected BibTeX Button Generates BibTeX Of All References
    Click    text=Generate BibTeX
    Page Should Contain Text    dawkins2009
    Page Should Contain Text    harjulehto2023
    Page Should Contain Text    meikalainen123

Only Selected References Get Generated As BibTeX
    Check Checkbox    id=dawkins2009
    Click    text=Generate BibTeX
    Page Should Contain Text    dawkins2009
    Page Should Not Contain Text    harjulehto2023
    Page Should Not Contain Text    meikalainen123

Only Selected References Get Deleted
    Check Checkbox    id=dawkins2009
    Handle Future Dialogs    action=Accept
    Click    text=Delete selected
    Page Should Not Contain Text    Richard Dawkins
    Page Should Contain Text    harjulehto2023
    Page Should Contain Text    meikalainen123

When No References Are Selected Deletion Button Deletes All References
    Handle Future Dialogs    action=Accept
    Click    text=Delete selected
    Page Should Not Contain Text    harjulehto2023
    Page Should Not Contain Text    meikalainen123