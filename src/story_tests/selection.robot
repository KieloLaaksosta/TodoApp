*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser And Create Test References
Suite Teardown    Close Browser
Test Setup        Go To    ${HOME_URL}

*** Test Cases ***
BibTeX Generates All References When No Selection
    Click    text=Generate BibTeX
    Page Should Contain Text    Download
    Page Should Contain Text    dawkins2009
    Page Should Contain Text    harjulehto2023
    Page Should Contain Text    meikalainen123

Only Selected References Get Generated As BibTeX
    Check Checkbox    id=dawkins2009
    Click    text=Generate BibTeX
    Page Should Contain Text    Download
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

Nothing Gets Deleted When Nothing Is Selected
    Handle Future Dialogs    action=Accept
    Click    text=Delete selected
    Page Should Contain Text    No references selected!
    Page Should Contain Text    harjulehto2023
    Page Should Contain Text    meikalainen123

Select All Checkbox Selects All Checkboxes
    Check Checkbox    id=select_all
    Click    text=Generate BibTeX
    Page Should Contain Text    Download
    Page Should Contain Text    harjulehto2023
    Page Should Contain Text    meikalainen123
