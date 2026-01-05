SELECT * FROM users;
SELECT * FROM hands;

-- @block
CREATE TABLE users (
    id INT unsigned NOT NULL AUTO_INCREMENT,
    user VARCHAR(150) NOT NULL,
    VPIPnumerator INT unsigned NOT NULL,
    VPIPdenominator INT unsigned NOT NULL,
    _3BETnumerator INT unsigned NOT NULL,
    _3BETdenominator INT unsigned NOT NULL,
    foldTo3BETnumerator INT unsigned NOT NULL,
    foldTo3BETdenominator INT unsigned NOT NULL,
    PRIMARY KEY (id)
);

CREATE TABLE hands (
    handID INT unsigned NOT NULL,
    PRIMARY KEY (handID)
);