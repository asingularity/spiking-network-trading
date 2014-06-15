# -*- coding: utf-8 -*-


function y = an_m_function(x)
    if ~isvector(x)
        error('Input must be a vector')
    end

    y = sum(x)/length(x);
end